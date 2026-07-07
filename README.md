# Quantum Calculator

This project includes a qiskit function that takes one input:
an integer $d$ and outputs a quantum circuit $\mathrm{QCalc}$
on $3d + 1$ qubits that implements the following:
$$
    \mathrm{QCalc} |x\rangle_d |y\rangle_d |z\rangle_1 |
0\rangle_d = \begin{cases}
    |x\rangle_d |y\rangle_d |z\rangle_1 |x + y \mod 2^d \rangle_d,
&\text{if $z = 0$,}\\
    |x\rangle_d |y\rangle_d |z\rangle_1 |x \cdot y \mod 2^d \rangle_d,
&\text{if $z = 1$}
\end{cases}
$$

Use the `interactive_run` function as follows
![img.png](img.png)

## Complexity

A size-$n$ Draper QFT adder uses $O(n^2)$ gates and depth $O(n^2)$, since it consists of a QFT, controlled phase rotations, and an inverse QFT.

For the $z=0$ branch, we use two size-$d$ adders, so this costs $O(d^2)$.

For the $z=1$ branch, multiplication is computed by shift-and-add:

$$
xy=\sum_{i=0}^{d-1} y_i(x2^i).
$$

This uses adders of sizes

$$
d,d-1,\ldots,1.
$$

Thus the cost is

$$
\sum_{n=1}^d O(n^2)=O(d^3).
$$

Therefore the total resources are:

| Resource | Gate Count | Gate Depth |
|----------|------------|------------|
| Estimate | $O(d^3)$   | $O(d^3)$   |