/**
 * Container-side network probe for the Medusa lab.
 *
 * Runs inside the one-off test container. It proves the things the lab claims
 * but must not assume:
 *   1. PostgreSQL and Redis are reachable from the test container.
 *   2. The internal Compose network really blocks outbound IP traffic
 *      (IPv4 and IPv6) and HTTPS, not only one address.
 *
 * Exit 0 only when dependencies are reachable and every external attempt
 * fails; exit 2 on any unexpected network state. This is a probe, not a test
 * of the Medusa source under review.
 */
const net = require("node:net")
const dns = require("node:dns")

const TIMEOUT_MS = 5000
const DEPENDENCY_ATTEMPTS = 3

function attempt(host, port, timeoutMs = TIMEOUT_MS) {
  return new Promise((resolve) => {
    const socket = net.connect({ host, port })
    const timer = setTimeout(() => {
      socket.destroy()
      resolve(false)
    }, timeoutMs)
    socket.on("connect", () => {
      clearTimeout(timer)
      socket.destroy()
      resolve(true)
    })
    socket.on("error", () => {
      clearTimeout(timer)
      resolve(false)
    })
  })
}

function lookup(host, timeoutMs = TIMEOUT_MS) {
  return new Promise((resolve) => {
    const timer = setTimeout(() => resolve(false), timeoutMs)
    dns.lookup(host, (error) => {
      clearTimeout(timer)
      resolve(!error)
    })
  })
}

async function retry(host, port, attempts = DEPENDENCY_ATTEMPTS) {
  for (let i = 0; i < attempts; i += 1) {
    if (await attempt(host, port)) return true
    if (i + 1 < attempts) await new Promise((resolve) => setTimeout(resolve, 1000))
  }
  return false
}

async function httpsGet(url) {
  try {
    const response = await fetch(url, { signal: AbortSignal.timeout(TIMEOUT_MS) })
    // Consume nothing; any response proves egress.
    return { reachable: true, status: response.status }
  } catch (error) {
    return { reachable: false, error: error.name }
  }
}

async function main() {
  const postgres = await retry("postgres", 5432)
  const redis = await retry("localhost", 6379)
  // Raw IP literals avoid DNS ambiguity; the hostname attempt also covers DNS.
  const external = {
    tcp_ipv4_1_1_1_1_443: await attempt("1.1.1.1", 443),
    tcp_ipv6_cloudflare_443: await attempt("2606:4700:4700::1111", 443),
    tcp_github_443: await attempt("github.com", 443),
  }
  const externalDns = await lookup("github.com")
  const externalHttps = await httpsGet("https://example.com")

  const report = {
    postgres,
    redis,
    ...external,
    // DNS lookups are informational: Docker's embedded DNS may resolve names
    // on an internal network, so DNS alone is not treated as egress.
    external_dns: externalDns,
    external_https: externalHttps,
  }
  console.log(JSON.stringify(report))

  const anyExternal = Object.values(external).some(Boolean) || externalHttps.reachable
  // A successful external connection is a lab defect, so it must fail the run
  // instead of being silently recorded.
  process.exit(postgres && redis && !anyExternal ? 0 : 2)
}

main().catch((error) => {
  console.log(JSON.stringify({ error: String(error) }))
  process.exit(2)
})
