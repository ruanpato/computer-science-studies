export function greeting(name) {
  return `hello from ${name}`;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  console.log(greeting(`Node ${process.versions.node}`));
}
