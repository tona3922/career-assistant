/** Index = level. Keep the meanings fixed, or old assessments change meaning. */
export const levels = [
  { name: "None", meaning: "not started" },
  { name: "Aware", meaning: "know what it is for" },
  { name: "Guided", meaning: "can do it with help" },
  { name: "Independent", meaning: "can do it alone" },
  { name: "Advanced", meaning: "can solve hard problems" },
  { name: "Expert", meaning: "others rely on you for it" },
];

/** Index + 1 = confidence: how sure you are that the level is right. */
export const confidences = [
  "Guessing",
  "Unsure",
  "Fairly sure",
  "Sure",
  "Very sure",
];
