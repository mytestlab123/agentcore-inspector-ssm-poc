const _ = require("lodash");

const words = _.words("safe vulnerability fixture");
if (words.length !== 3) {
  throw new Error("fixture test failed");
}

console.log("fixture test passed");
