// Gemensamt mjukt ljus: ytan vänder sig sakta bort från solen, som i en målning.
vec3 lin(vec3 c) { c = max(c, vec3(0.0)); c = mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, 0.92); return pow(c * 0.95 + 0.035, vec3(1.44)); }
float mjukt(float d) { return smoothstep(-0.25, 0.85, d); }
