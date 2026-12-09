import re

with open('scratch/build_report_full.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace any backslash math commands in text strings
replacements = [
    (r'\approx', '≈'),
    (r'\alpha', 'α'),
    (r'\beta', 'β'),
    (r'\gamma', 'γ'),
    (r'\theta', 'θ'),
    (r'\phi', 'φ'),
    (r'\sigma', 'σ'),
    (r'\tau', 'τ'),
    (r'\rho', 'ρ'),
    (r'\mu', 'μ'),
    (r'\Delta', 'Δ'),
    (r'\nabla', '∇'),
    (r'\in', '∈'),
    (r'\sum', '∑'),
    (r'\times', '×'),
    (r'\odot', '⊙'),
    (r'\xi', 'ξ'),
    (r'\epsilon', 'ε'),
    (r'\sim', '~'),
    (r'\Omega', 'Ω'),
    (r'\mathbb{E}', 'E'),
    (r'\mathcal{R}', 'R'),
    (r'\mathcal{H}', 'H'),
    (r'\mathcal{N}', 'N'),
    (r'\mathcal{S}', 'S'),
    (r'\mathcal{A}', 'A'),
    (r'\mathcal{P}', 'P'),
    (r'\mathcal{O}', 'O'),
    (r'\pi', 'π'),
    (r'\dots', '...'),
    (r'\cdot', '·'),
    (r'\le', '≤'),
    (r'\ge', '≥'),
    (r'\bar{\phi}', 'φ̄'),
    (r'\tilde{a}', 'ã'),
    (r'\hat{v}', 'v̂'),
    (r'\hat{x}', 'x̂'),
    (r'\hat{A}', 'Â'),
    (r'\text{base}', 'base'),
    (r'\text{ego}', 'ego'),
    (r'\text{progress}', 'progress'),
    (r'\text{velocity}', 'velocity'),
    (r'\text{safety}', 'safety'),
    (r'\text{signal}', 'signal'),
    (r'\text{CLIP}', 'CLIP'),
    (r'\text{VF}', 'VF'),
    (r'\text{clip}', 'clip'),
    (r'\text{targ}', 'targ'),
    (r'\text{rel}', 'rel'),
    (r'\text{safe}', 'safe'),
    (r'\text{m/s}', 'm/s'),
    (r'\text{D}', 'D'),
    (r'\mathbf{s}', 's'),
    (r'\mathbb{R}^{19}', 'R¹⁹'),
    (r'v_{\max}', 'v_max'),
    (r'\left(', '('),
    (r'\right)', ')'),
    (r'\left[', '['),
    (r'\right]', ']'),
    (r'\{', '{'),
    (r'\}', '}'),
    (r'$$', ''),
]

# We should do replacements carefully
for pat, rep in replacements:
    content = content.replace(pat, rep)

with open('scratch/build_report_full.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Replacement complete.")
