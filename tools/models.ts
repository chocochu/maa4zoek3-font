import { $ } from "bun";
import { scripts } from "../package.json";

const models = Array.from(new Bun.Glob("tests/model_*.py").scanSync(), (path) => {
  const name = /^tests\/model_([a-z][a-z0-9_]*)\.py$/.exec(path)?.[1];
  if (!name || Reflect.get(scripts, `test:${name}`) !== `bun run model ${path}`) {
    throw new Error(`Add a matching test script for ${path} in package.json`);
  }
  return name;
}).toSorted();
if (!models.length) throw new Error("No TLA-Py models found");

if (Bun.argv.includes("--list")) {
  console.log(JSON.stringify(models));
} else {
  // Build the shared wall once before the independent suites start.
  await $`bun run ensure:experiments`;
  await $`bun run --parallel ${models.map((name) => `test:${name}`)}`;
}
