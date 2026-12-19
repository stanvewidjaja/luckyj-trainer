require('./agari.js');

console.log("Starting tests...");

// 123m 456m 789m 123p 11s
console.assert(
  isAgari34Array([
    1,1,1,1,1,1,1,1,1,
    1,1,1,0,0,0,0,0,0,
    2,0,0,0,0,0,0,0,0,
    0,0,0,0,0,0,0
  ]),
  "Four sequences failed"
);

// 111m 222m 333m 444m 55m
console.assert(
  isAgari34Array([
    3,3,3,3,2,0,0,0,0,
    0,0,0,0,0,0,0,0,0,
    0,0,0,0,0,0,0,0,0,
    0,0,0,0,0,0,0
  ]),
  "Triplets failed"
);

// Seven pairs
console.assert(
  isAgari34Array([
    2,2,2,2,2,2,2,0,0,
    0,0,0,0,0,0,0,0,0,
    0,0,0,0,0,0,0,0,0,
    0,0,0,0,0,0,0
  ]),
  "Chiitoitsu failed"
);

// Kokushi
console.assert(
  isAgari34Array([
    2,0,0,0,0,0,0,0,1,
    1,0,0,0,0,0,0,0,1,
    1,0,0,0,0,0,0,0,1,
    1,1,1,1,1,1,1
  ]),
  "Kokushi failed"
);

// No pair
console.assert(
  !isAgari34Array([
    1,1,1,1,1,1,1,1,1,
    1,1,1,0,0,0,0,0,0,
    1,1,0,0,0,0,0,0,0,
    0,0,0,0,0,0,0
  ]),
  "Broken hand should fail"
);

console.log("Tests complete.");