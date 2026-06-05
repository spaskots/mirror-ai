// Indeksi za emocije (samo one koje želimo da crtamo)
export const EYEBROW_L = [70, 63, 105, 66, 107];
export const EYEBROW_R = [336, 296, 334, 293, 300];

export const EYE_L = [33, 160, 158, 133, 153, 144];
export const EYE_R = [362, 385, 387, 263, 373, 380];

export const MOUTH_OUT = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 308];
export const MOUTH_IN  = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415];

export const NOSE_MAIN = [1, 2, 98, 327];
export const NOSTRILS  = [49, 279];

export const CHIN = [152];
export const JAW  = [172, 397];

// Spojimo sve
const FACE_ALLOWED_RAW = [
  ...EYEBROW_L, ...EYEBROW_R,
  ...EYE_L, ...EYE_R,
  ...MOUTH_OUT, ...MOUTH_IN,
  ...NOSE_MAIN, ...NOSTRILS,
  ...CHIN, ...JAW
];

// Izbacimo duplikate, ali *zadržimo redosled*
//export const FACE_ALLOWED = [...new Set(FACE_ALLOWED_RAW)];

export const FACE_ALLOWED = [
  385, 1, 387, 2, 133, 263, 397, 14, 144, 17, 146, 402, 405, 279, 152,
  153, 158, 415, 160, 33, 291, 293, 296, 300, 172, 49, 178, 308, 181,
  314, 61, 317, 63, 318, 321, 66, 324, 70, 327, 334, 78, 336, 84, 87,
  88, 91, 95, 98, 105, 362, 107, 373, 375, 380
];



export const LEFT_EYE_OUTER  = 33;
export const RIGHT_EYE_OUTER = 263;

export const HAND_ALLOWED = Array.from({ length: 21 }, (_, i) => i);