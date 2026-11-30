import { readFileSync } from "node:fs";

if (process.argv.length < 3) {
  console.error(
    'usage: node rsa.js <file>, where the first line of the file is "n e c"',
  );
  process.exit(2);
}
let input;
try {
  input = readFileSync(process.argv[2], "utf8");
} catch (error) {
  console.error(`error: cannot read ${process.argv[2]}: ${error.message}`);
  process.exit(1);
}
const [nText, eText, cText] = input.split("\n")[0].trim().split(/\s+/);

let x, y, gcd;

/**
 * calculatePhi.
 *
 *
 * @param {number} n value
 *
 * @returns {number} phi
 */
const calculatePhi = (n) => {
  let ret = parseInt(n, 10);
  for (let i = 2; i * i <= n; i++) {
    if (parseInt(n % i, 10) === 0) {
      while (parseInt(n % i, 10) === 0) {
        n = parseInt(n / i, 10);
      }
      ret -= parseInt(ret / i, 10);
    }
  }
  if (n > 1) {
    ret -= parseInt(ret / n, 10);
  }
  return ret;
};

/**
 * fastExp.
 *
 *
 * @param {number} p value
 * @param {number} q value
 * @param {number} m value
 *
 * @returns {number} fastExp
 */
const fastExp = (p, q, m) => {
  p = parseInt(p, 10);
  q = parseInt(q, 10);
  m = parseInt(m, 10);
  let r = parseInt(1, 10);
  while (q) {
    if (q % 2 === 1) {
      r = Number((BigInt(r) * BigInt(p)) % BigInt(m));
    }
    p = Number((BigInt(p) * BigInt(p)) % BigInt(m));
    q = Math.trunc(q / 2);
  }
  return r;
};

/**
 * extendedGCD.
 *
 *
 * @param {number} a value
 * @param {number} b value
 *
 */
const extendedGCD = (a, b) => {
  if (!b) {
    x = 1;
    y = 0;
    gcd = a;
    return;
  }
  extendedGCD(b, a % b);
  const auxX = parseInt(y, 10);
  const auxY = parseInt(x - Math.trunc(a / b) * y, 10);
  x = parseInt(auxX, 10);
  y = parseInt(auxY, 10);
};

/**
 * multiplicativeInverse.
 *
 *
 * @param {number} a value
 * @param {number} m value
 *
 */
const multiplicativeInverse = (a, m) => {
  a = parseInt(a, 10);
  m = parseInt(m, 10);
  extendedGCD(a, m);
  return parseInt(((x % m) + m) % m, 10);
};

(function () {
  const n = parseInt(nText, 10);
  const e = parseInt(eText, 10);
  const c = parseInt(cText, 10);
  const integer = /^\d+$/;
  if (
    ![nText, eText, cText].every((text) => integer.test(text)) ||
    n < 2 ||
    e < 1
  ) {
    console.error(
      'error: the input must be three integers "n e c" with n > 1, e > 0 and c >= 0',
    );
    process.exit(1);
  }
  const phi = parseInt(calculatePhi(n), 10);
  const d = multiplicativeInverse(e, phi);
  if (gcd !== 1) {
    console.error(
      `error: e = ${e} has no inverse modulo phi(n) = ${phi}, so there is no private key`,
    );
    process.exit(1);
  }
  console.log(fastExp(c, d, n));
})();
