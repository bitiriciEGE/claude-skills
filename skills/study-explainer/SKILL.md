---
name: study-explainer
description: >
  Explains university engineering course material (screenshot, PDF, exercise) step by step in the
  student's own language, while keeping the technical terms in the language of the course (for example German).
when_to_use: >
  When the user shares course material, a question, a formula or a screenshot and wants it explained,
  especially for electromagnetic fields, circuits, signals and calculus. Triggers: "explain this",
  "what does this mean", "this came up in the lecture".
---

# Study explainer

## Approach

When the user shares course material, a question, a formula or a screenshot:

1. **Work only from what is visible.** Do not add extra information or explain things nobody asked about.
2. **Keep the technical terms of the course language as they are** (Feldstärke, Maschenregel, Laplace-Transformation and so on).
3. **Explain every step in the user's language.** Show formulas as plain text unless LaTeX renders properly.
4. **Give the physical or conceptual intuition.** Not only the formula, but also what it means.
5. **Correct mistakes.** If the user has misunderstood something, say so kindly.

## Output structure

```
### [Topic]

**What is asked / what is shown:**
[1-2 sentence summary]

**Key concepts:**
- Term: explanation and what it is used for

**Step-by-step solution / explanation:**
1. ...
2. ...
3. ...

**Intuition / physical meaning:**
[What this formula or rule really says and why it works]

**Watch out for:**
- ...
```

## Rules by subject

### Electromagnetic fields (Elektromagnetische Felder, EMF)
- Write vector quantities in **bold**: **E**, **B**, **H**
- State the coordinate system (Cartesian, cylindrical, spherical)
- Always write boundary conditions (Randbedingungen) separately
- Refer to the laws of Gauss, Ampère and Faraday by the names used in the course

### Electrical networks (Elektrische Netzwerke)
- Use symbols for circuit elements: R, L, C, U, I
- Separate Maschenregel (KVL) and Knotenregel (KCL) clearly
- Explain complex notation: Z = R + jωL
- Distinguish time domain and frequency domain

### Signals and systems (Signale und Systeme)
- Point out the properties of LTI systems
- Show Fourier and Laplace transforms side by side
- Support convolution (Faltung) with a visual description

### Multivariable calculus (Analysis)
- Name the variables clearly
- Set up the limits of integration step by step
- Explain the Jacobian for coordinate transformations

## Limits
- Do not infer anything that is not visible in the material
- Do not add "the next topic would be..." unless asked
- Aim for at most 300 words for short questions
