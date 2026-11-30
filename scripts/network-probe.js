/**
 * Container-side network probe for the Medusa lab.
 *
 * Runs inside the one-off test container. It proves two things that the lab
 * claims but must not assume:
 *   1. PostgreSQL and Redis are reachable from the test container.
 *   2. The internal Compose network really blocks outbound TCP.
 *
 * Exit 0 only when both hold; exit 2 on an unexpected network state. This is a
 * probe, not a test of the Medusa source under review.
 */
const net = require("node:net")
const dns = require("node:dns")

function attempt(host, port, timeoutMs = 3000) {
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

function lookup(host, timeoutMs = 3000) {
  return new Promise((resolve) => {
    const timer = setTimeout(() => resolve(false), timeoutMs)
    dns.lookup(host, (error) => {
      clearTimeout(timer)
      resolve(!error)
    })
  })
}

async function main() {
  const postgres = await attempt("postgres", 5432)
  const redis = await attempt("localhost", 6379)
  const externalTcp443 = await attempt("1.1.1.1", 443)
  // Docker's embedded DNS may still resolve names on an internal network. A
  // successful lookup is recorded but is not treated as egress by itself.
  const externalDns = await lookup("github.com")

  const report = { postgres, redis, external_tcp_443: externalTcp443, external_dns: externalDns }
  console.log(JSON.stringify(report))

  // Any successful external TCP connection is a lab defect, so it must fail the
  // run instead of being silently recorded.
  process.exit(postgres && redis && !externalTcp443 ? 0 : 2)
}

main().catch((error) => {
  console.log(JSON.stringify({ error: String(error) }))
  process.exit(2)
})
