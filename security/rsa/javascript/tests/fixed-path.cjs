// Loaded with node --require: rsa.js reads its input from a fixed file named rsa_in_1, so this hands it the
// file named in RSA_INPUT instead.
const fs = require('fs');
const readFileSync = fs.readFileSync;
fs.readFileSync = (path, ...rest) =>
  String(path).endsWith('/rsa_in_1') ? readFileSync(process.env.RSA_INPUT, ...rest) : readFileSync(path, ...rest);
