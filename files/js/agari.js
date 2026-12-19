/* Ported directly from the github repo below:
 * https://github.com/MahjongRepository/mahjong/blob/master/mahjong/agari.py 
 */

toMeld = function(tiles, d) {
  return (
    tiles[d]
    | (tiles[d + 1] << 3)
    | (tiles[d + 2] << 6)
    | (tiles[d + 3] << 9)
    | (tiles[d + 4] << 12)
    | (tiles[d + 5] << 15)
    | (tiles[d + 6] << 18)
    | (tiles[d + 7] << 21)
    | (tiles[d + 8] << 24)
  );
};

isAtamaMentsu = function(nn, m) {
  if (nn === 0) {
    if ((m & (7 << 6)) >= (2 << 6) &&
        isMentsu(m - (2 << 6))) {
      return true;
    }

    if ((m & (7 << 15)) >= (2 << 15) &&
        isMentsu(m - (2 << 15))) {
      return true;
    }

    if ((m & (7 << 24)) >= (2 << 24) &&
        isMentsu(m - (2 << 24))) {
      return true;
    }

  } else if (nn === 1) {
    if ((m & (7 << 3)) >= (2 << 3) &&
        isMentsu(m - (2 << 3))) {
      return true;
    }

    if ((m & (7 << 12)) >= (2 << 12) &&
        isMentsu(m - (2 << 12))) {
      return true;
    }

    if ((m & (7 << 21)) >= (2 << 21) &&
        isMentsu(m - (2 << 21))) {
      return true;
    }

  } else if (nn === 2) {
    if ((m & 7) >= 2 &&
        isMentsu(m - 2)) {
      return true;
    }

    if ((m & (7 << 9)) >= (2 << 9) &&
        isMentsu(m - (2 << 9))) {
      return true;
    }

    if ((m & (7 << 18)) >= (2 << 18) &&
        isMentsu(m - (2 << 18))) {
      return true;
    }
  }

  return false;
};

isMentsu = function(m) {
  var a, b, c, i;

  a = m & 7;
  b = 0;
  c = 0;

  if (a === 1 || a === 4) {
    b = 1;
    c = 1;
  } else if (a === 2) {
    b = 2;
    c = 2;
  }

  m >>= 3;
  a = (m & 7) - b;

  if (a < 0) {
    return false;
  }

  for (i = 0; i < 6; i++) {
    b = c;
    c = 0;

    if (a === 1 || a === 4) {
      b += 1;
      c += 1;
    } else if (a === 2) {
      b += 2;
      c += 2;
    }

    m >>= 3;
    a = (m & 7) - b;

    if (a < 0) {
      return false;
    }
  }

  m >>= 3;
  a = (m & 7) - c;

  return a === 0 || a === 3;
};

/* Faithful to the source.
 * tiles_34 is an array of counts.
 */
isAgari34Array = function(tiles_34) {
  var tiles, i, j, pairCount;
  tiles = tiles_34; 
  
  j =
  (1 << tiles[27])
  | (1 << tiles[28])
  | (1 << tiles[29])
  | (1 << tiles[30])
  | (1 << tiles[31])
  | (1 << tiles[32])
  | (1 << tiles[33]);

  if (j >= 0x10) {
    return false;
  }

  // 13 orphans
  if (((j & 3) === 2)
    && tiles[0]
    * tiles[8]
    * tiles[9]
    * tiles[17]
    * tiles[18]
    * tiles[26]
    * tiles[27]
    * tiles[28]
    * tiles[29]
    * tiles[30]
    * tiles[31]
    * tiles[32]
    * tiles[33]
    === 2) {
    return true;
  }

  // seven pairs
  pairCount = 0;

  for (i = 0; i < 34; i++) {
    if (tiles[i] === 2) {
      pairCount++;
    }
  }

  if (!(j & 10) && pairCount === 7) {
    return true;
  }

  if (j & 2) {
    return false;
  }

  var n00, n01, n02, n10, n11, n12, n20, n21, n22;
  var n0, n1, n2;

  n00 = tiles[0] + tiles[3] + tiles[6];
  n01 = tiles[1] + tiles[4] + tiles[7];
  n02 = tiles[2] + tiles[5] + tiles[8];

  n10 = tiles[9] + tiles[12] + tiles[15];
  n11 = tiles[10] + tiles[13] + tiles[16];
  n12 = tiles[11] + tiles[14] + tiles[17];

  n20 = tiles[18] + tiles[21] + tiles[24];
  n21 = tiles[19] + tiles[22] + tiles[25];
  n22 = tiles[20] + tiles[23] + tiles[26];

  n0 = (n00 + n01 + n02) % 3;
  if (n0 === 1) {
    return false;
  }

  n1 = (n10 + n11 + n12) % 3;
  if (n1 === 1) {
    return false;
  }

  n2 = (n20 + n21 + n22) % 3;
  if (n2 === 1) {
    return false;
  }

  if (
    (n0 === 2)
    + (n1 === 2)
    + (n2 === 2)
    + (tiles[27] === 2)
    + (tiles[28] === 2)
    + (tiles[29] === 2)
    + (tiles[30] === 2)
    + (tiles[31] === 2)
    + (tiles[32] === 2)
    + (tiles[33] === 2)
    !== 1
  ) {
    return false;
  }

  var nn0, m0, nn1, m1, nn2, m2;

  nn0 = (n00 + 2 * n01) % 3;
  m0 = toMeld(tiles, 0);

  nn1 = (n10 + 2 * n11) % 3;
  m1 = toMeld(tiles, 9);

  nn2 = (n20 + 2 * n21) % 3;
  m2 = toMeld(tiles, 18);

  if (j & 4) {
    return !(n0 || nn0 || n1 || nn1 || n2 || nn2)
      && isMentsu(m0)
      && isMentsu(m1)
      && isMentsu(m2);
  }

  if (n0 === 2) {
    return !(n1 || nn1 || n2 || nn2)
      && isMentsu(m1)
      && isMentsu(m2)
      && isAtamaMentsu(nn0, m0);
  }

  if (n1 === 2) {
    return !(n2 || nn2 || n0 || nn0)
      && isMentsu(m2)
      && isMentsu(m0)
      && isAtamaMentsu(nn1, m1);
  }

  return !(n0 || nn0 || n1 || nn1)
    && isMentsu(m0)
    && isMentsu(m1)
    && isAtamaMentsu(nn2, m2);

};

/* tiles_34 has 1, 4, 7, 10, or 13 tiles. */
isTenpai34Array = function(tiles_34) {
  var i, testTiles;
  testTiles = tiles_34.concat([]);

  for (i = 0; i < 34; i++) {
    testTiles[i]++;

    if (isAgari34Array(testTiles)) {
      return true;
    }

    testTiles[i]--;
  }

  return false;
};

/* Calls isTenpai34Array multiple times to determine which tiles
 * can be discarded for tenpai.
 * tiles_34 has 2, 5, 8, 11 or 14 tiles. 
 */
findTenpaiDiscards34Array = function(tiles_34) {
  var result, i, testTiles;
  testTiles = tiles_34.concat([]);

  result = [];

  for (i = 0; i < 34; i++) {

    if (testTiles[i] === 0) {
      continue;
    }

    testTiles[i]--;

    if (isTenpai34Array(testTiles)) {
      result.push(i);
    }

    testTiles[i]++;
  }

  return result;
};
