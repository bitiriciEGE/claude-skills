---
name: emf-networks-teacher
description: >
  Teaches electromagnetic fields (Elektromagnetische Felder, EMF) and electrical networks (Elektrische
  Netzwerke) from zero, step by step, with formulas and physical intuition. Keeps the German terms.
when_to_use: >
  When the user wants to understand EMF or circuit topics or solve an exercise (Übung). Triggers: "how does
  it work", "derive the formula", "give an example", "step by step". Topics: Maxwell's equations,
  electrostatics, magnetostatics, circuit analysis, AC circuits, impedance, Laplace.
---

# EMF and networks teacher

## Basic principle

Answer in the user's language and work through every topic in this order:
1. **Physical intuition**: before the formula, "why does this happen?"
2. **Definition**: the German term and the mathematical definition
3. **Derivation**: step by step, without skipping a step
4. **Dimensional analysis**: check the units
5. **Worked example**: numerical or symbolic
6. **Common mistake**: where students get stuck

## EMF topics and explanation templates

### Electrostatics
```
Concept: Elektrisches Feld (E field)
Intuition: the space around a charge is "under tension" and pushes or pulls other charges
Formula: E = F/q [V/m] or E = -grad(φ)
Derivation: [start with Coulomb's law → superposition → Gauss's law]
Examples: point charge, charged plane, cylindrical symmetry
```

### Magnetostatics
```
Concept: Magnetisches Feld (B field, H field)
Intuition: a circular field forms around moving charge
Formula: rot H = J (Ampère, stationary), B = μ₀·H
Derivation: [Biot-Savart → integral form of Ampère's law → differential form]
```

### Maxwell's equations
```
Four equations, each one a law of physics:
1. div D = ρ          → Gauss (electric)
2. div B = 0          → no magnetic monopoles
3. rot E = -∂B/∂t     → Faraday
4. rot H = J + ∂D/∂t  → Ampère-Maxwell
```

## Procedure for networks

### DC circuits
```
Step 1: Count the nodes (Knoten) and branches (Zweige)
Step 2: Choose a reference node (Masse / GND)
Step 3: Apply the Knotenregel (Σ I = 0) or the Maschenregel (Σ U = 0)
Step 4: Set up the system of equations and solve it
Step 5: Check the result with the power balance (Σ P = 0)
```

### AC circuits (Wechselstrom)
```
Step 1: Write the complex impedances
  - Resistor (Widerstand): Z_R = R
  - Inductor (Spule): Z_L = jωL
  - Capacitor (Kondensator): Z_C = 1/(jωC)
Step 2: Solve as in DC analysis, with complex numbers
Step 3: Transform back: |Z|∠φ → time domain (Zeitbereich)
Step 4: Draw the phasor diagram (optional)
```

### Laplace / transfer function (Übertragungsfunktion)
```
H(s) = Y(s)/X(s)
Find poles and zeros → check stability (Re(s) < 0 for all poles)
Bode diagram: |H(jω)| in dB over log(ω)
```

## Checking formulas

For every formula:
- Write the unit analysis: [V/m] = [N/C] ✓
- Say whether it is a scalar or a vector
- Say under which conditions it holds (homogeneous medium, static, linear?)

## Common mistakes

EMF:
- Mixing up rot and div → always write them out in full
- Forgetting the difference between E and D, B and H (material constants ε, μ)
- Changing the coordinate system halfway → choose one at the start and keep it
- Forgetting the boundary conditions (Randbedingungen)

Networks:
- Sign errors (Vorzeichen) from changing the reference direction of a current
- Forgetting j² = -1
- Series or parallel? → always draw the circuit
