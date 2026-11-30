**Keywords:** learning with errors; decryption failure rate; exact
computation; saddlepoint approximation; importance sampling;
reproducibility; post-quantum cryptography.

# Introduction

The Learning with Errors (LWE) problem (Regev 2009, 2010) and its ring
and module variants (Lyubashevsky, Peikert, and Regev 2010; Langlois and
Stehlé 2015) underlie the NIST standard ML-KEM (National Institute of
Standards and Technology 2024; Bos et al. 2018). LWE-based encryption
adds small errors to linear equations modulo $q$; decryption succeeds as
long as an accumulated combination of these errors stays inside a
decoding region. A small decryption-failure rate (DFR) is tolerated, but
it is not merely a reliability figure: it enters the security bound of
Fujisaki–Okamoto-type transforms (Hofheinz, Hövelmanns, and Kiltz 2017),
and failures can be exploited (D’Anvers et al. 2019; D’Anvers, Rossi,
and Virdia 2020; Bindel and Schanck 2020). Because practical DFRs are
around $2^{-128}$ or smaller, they cannot be observed; designers compute
them by convolution under independence assumptions (Avanzi et al. 2021;
CRYSTALS-Kyber team 2023) or bound them analytically (Lindner and
Peikert 2011).

This paper asks a deliberately modest question: *in a setting where the
exact DFR can be computed, how accurate are the standard estimation
methods, and where do they fail?* We use Regev’s original one-bit
scheme (Regev 2009) at small parameters, where exact rational
computation is feasible, as ground truth.

#### Contributions.

\(1\) An exact characterisation of decoding regions and of the
perfect-correctness threshold for every modulus $q\ge4$
(Section <a href="#sec:theory" data-reference-type="ref"
data-reference="sec:theory">4</a>); (2) a reproducible, exactly verified
benchmark of 136 configurations
(Section <a href="#sec:design" data-reference-type="ref"
data-reference="sec:design">6</a>); (3) a quantitative comparison of
five analytic methods, direct Monte Carlo and importance sampling
against exact values, including the near-threshold regime and the spread
of the DFR over keys
(Section <a href="#sec:results" data-reference-type="ref"
data-reference="sec:results">7</a>). We regard this as a *methodological
and replication study*; we do not claim new cryptographic results.

# Related work

Exact or near-exact DFR computation for real schemes is mature: the
Kyber team’s script (CRYSTALS-Kyber team 2023; Avanzi et al. 2021),
key-conditional analysis (Fang, Wang, and Zhao 2022), dependency effects
between coefficient failures (D’Anvers, Vercauteren, and Verbauwhede
2019), exact FFT tails of centred-binomial noise compared with Hoeffding
and Bernstein bounds (Chen, Kadlec, et al. 2026), saddlepoint and
chi-squared approximations for lattice-encoded schemes (Zhou et al.
2026), multidimensional decoders (Fang, Li, and Zhao 2026),
exponentially tilted exact tails (Xiao 2026) and faster estimators (Cam
2026). The precision of DFR computations has been analysed (Wang, Wang,
and Jia 2024), and correctness bounds have been formally
verified (Barbosa et al. 2025). The effect of the secret/noise
distribution on the DFR is studied in (Bhattacharya et al. 2019; Shao et
al. 2024); centred binomial noise was introduced in practice by (Alkim
et al. 2016), with Rényi-divergence arguments for distribution
substitutions (Bai et al. 2018). Discrete Gaussians and their tails are
classical (Gentry, Peikert, and Vaikuntanathan 2008; Micciancio and
Regev 2007; Banaszczyk 1993; Micciancio and Walter 2017). Statistical
tools follow (Wilson 1927; Clopper and Pearson 1934; Brown, Cai, and
DasGupta 2001; Hanley and Lippman-Hand 1983); importance sampling
follows (Siegmund 1976; Sadowsky 1996; Asmussen and Glynn 2007); the
saddlepoint approximation is that of Lugannani and Rice (Lugannani and
Rice 1980). The NTT background is (Cooley and Tukey 1965; Pollard 1971;
Longa and Naehrig 2016; Seiler 2018; Lyubashevsky and Seiler 2019). Most
recent works in this list were consulted at abstract level only.

# Research gap

We did not find a published benchmark that compares several standard
approximations, Monte Carlo and importance sampling against *exact
rational* ground truth for Regev’s *unstructured* one-bit scheme,
including the perfect-correctness threshold and the distribution of
per-key DFRs. Closest are (Chen, Kadlec, et al. 2026) (Kyber-like
parameters, concentration bounds) and (Fang, Wang, and Zhao 2022)
(concrete Kyber keys). The gap is narrow and the absence of a result in
our search does not prove that no such work exists.

# Mathematical preliminaries and problem formulation

Let $n,m,q$ be integers, $\chi$ a symmetric error law on $\mathbb Z$
with support in $[-B,B]$. Regev’s scheme (Regev 2009):
$A\leftarrow\mathbb Z_q^{m\times n}$, $s\leftarrow\mathbb Z_q^n$,
$e\leftarrow\chi^m$, $b=As+e$; to encrypt $\mu\in\{0,1\}$ choose
$r\leftarrow\{0,1\}^m$ and output
$(u,v)=(A^\top r,\langle b,r\rangle+\mu\lfloor q/2\rfloor)$; decrypt
$d=v-\langle u,s\rangle$. We define $\mathrm{DFR}_{\mathrm{avg}}$ over
keys, encryption randomness and a uniform message bit, and the per-key
$\mathrm{DFR}(e)$ for a fixed key.

<div id="def:dec" class="definition">

**Definition 1** (Decoder). Let $q\ge 4$, $h=\lfloor q/2\rfloor$,
$c=q-h$ and $|x|_q=\min_{k\in\mathbb Z}|x-kq|$. $\mathrm{Dec}_q(d)=0$ if
$|d|_q<|d-h|_q$ and $1$ otherwise (ties decode to $1$).

</div>

<div id="lem:region" class="lemma">

**Lemma 2** (Decoding region). *With $a_0=\lceil c/2\rceil-1$ and
$b_0=\lceil h/2\rceil-1$,
$\mathrm{Dec}_q(x)=0 \iff x \bmod q\in C_0:=\{-a_0,\dots,b_0\}\bmod q$.*

</div>

<div class="proof">

*Proof.* Use the representative $x\in[-c+1,h]$. If $0\le x\le h$ then
$|x|_q=x$ and $|x-h|_q=h-x$, so $\mathrm{Dec}=0\iff 2x<h\iff x\le b_0$.
If $-c+1\le x\le -1$ then $|x|_q=-x$ and, because $h-c\in\{0,-1\}$,
$|x-h|_q=x+c$; hence $\mathrm{Dec}=0\iff -2x<c\iff -x\le a_0$. ◻

</div>

<div id="thm:identity" class="theorem">

**Theorem 3** (Noise identity). *For Regev’s scheme,
$d-\mu h\equiv\langle r,e\rangle \pmod q$. In particular the decryption
outcome, and hence every failure probability, is independent of $A$, $s$
and $n$.*

</div>

<div class="proof">

*Proof.*
$d=\langle As+e,r\rangle+\mu h-\langle A^{\top}r,s\rangle=\langle e,r\rangle+\mu h \pmod q$. ◻

</div>

<div id="thm:threshold" class="theorem">

**Theorem 4** (Perfect-correctness threshold). *Let
$M^\ast=\lceil h/2\rceil-1=\lfloor (q-2)/4\rfloor$. If
$\operatorname{supp}\chi\subseteq[-B,B]$ and $mB\le M^\ast$, decryption
never fails. If moreover $\chi(k)>0$ for all $|k|\le B$ and
$mB\ge M^\ast+1$, then $\mathrm{DFR}\ge \tfrac12\Pr[S=M^\ast+1]>0$.*

</div>

<div class="proof">

*Proof.* For $\mu=0$, $|S|\le M^\ast=b_0\le a_0$, so $S\in C_0$. For
$\mu=1$,
$b_0+1=\lceil h/2\rceil\le S+h\le h+\lfloor c/2\rfloor=q-a_0-1$, so
$S+h\notin C_0$. Conversely $S=b_0+1$ has positive probability and is
decoded as $1$ when $\mu=0$. The identity
$\lceil\lfloor q/2\rfloor/2\rceil-1=\lfloor (q-2)/4\rfloor$ follows by
checking $q\bmod 4$. ◻

</div>

<div id="thm:exact" class="theorem">

**Theorem 5** (Exact failure probability). *With
$S=\sum_{i=1}^m r_ie_i$, $r_i\sim\mathrm{Bernoulli}(1/2)$, $e_i\sim\chi$
independent and $\mu$ uniform,
$$\mathrm{DFR}=\tfrac12\Pr[S\bmod q\notin C_0]+\tfrac12\Pr[(S+h)\bmod q\in C_0],$$
and $S$ is the $m$-fold convolution of $X=re$ with
$\Pr[X=0]=\tfrac12+\tfrac12\chi(0)$ and $\Pr[X=x]=\tfrac12\chi(x)$ for
$x\neq0$.*

</div>

<div id="lem:moments" class="lemma">

**Lemma 6** (Moments). *For symmetric $\chi$ with variance $\sigma^2$:
$\operatorname{Var}X=\sigma^2/2$ and
$\operatorname{kurt}X=2\operatorname{kurt}\chi$; the excess kurtosis of
$S$ is $(\operatorname{kurt}X-3)/m$. For $\mathrm{CBD}(\eta)$,
$\operatorname{kurt}\chi=3-1/\eta$, so $S$ is leptokurtic.*

</div>

<div id="prop:is" class="proposition">

**Proposition 7** (Importance sampling). *Let
$p_\theta(x)=p(x)e^{\theta x-K(\theta)}$ and
$Q=\tfrac12p_\theta^{\otimes m}+\tfrac12p_{-\theta}^{\otimes m}$ for
symmetric $p$. Then
$dP/dQ=e^{mK(\theta)}/\cosh(\theta S)\le e^{mK(\theta)}$, so the
estimator $f(S)\,dP/dQ$ is unbiased with finite variance.*

</div>

Proofs of Lemma <a href="#lem:moments" data-reference-type="ref"
data-reference="lem:moments">6</a> and a discussion of counterexamples
(e.g. non-contiguous support) are in the supplementary file
`theory/THEOREMS_AND_PROOFS.md`.
Theorem <a href="#thm:identity" data-reference-type="ref"
data-reference="thm:identity">3</a> implies that the DFR does not depend
on $n$, $A$ or $s$; dimension matters only through any rule linking $m$
to $n$. Lemma <a href="#lem:moments" data-reference-type="ref"
data-reference="lem:moments">6</a> shows that the random subset makes
the noise *leptokurtic*: for $\mathrm{CBD}(\eta)$,
$\operatorname{kurt}(re)=6-2/\eta>3$.

# Computational methodology

**Exact path.** The law of $S$ is the $m$-fold convolution of $X=re$,
computed by binary exponentiation of an integer polynomial;
$\mathrm{DFR}$ follows from
Theorem <a href="#thm:exact" data-reference-type="ref"
data-reference="thm:exact">5</a> as a `Fraction`. **Float path.** For
irrational (Gaussian) noise we use float64 convolutions of non-negative
arrays with a proved bound covering truncation
($|\Delta\mathrm{DFR}|\le m\varepsilon$) and rounding. **Per-key path.**
Subset-sum dynamic programming over $r$. **Approximations.** Normal
(with and without continuity correction) on the periodic failure set;
Lugannani–Rice saddlepoint (Lugannani and Rice 1980) at $a-\tfrac12$;
Hoeffding (Hoeffding 1963) and optimised Chernoff bounds applied to four
half-lines containing the failure event. **Monte Carlo.** One fresh key
per trial (i.i.d. trials for $\mathrm{DFR}_{\mathrm{avg}}$).
**Importance sampling.** Equal mixture of $\pm\theta$ exponential tilts
with likelihood ratio $e^{mK(\theta)}/\cosh(\theta S)$
(Proposition <a href="#prop:is" data-reference-type="ref"
data-reference="prop:is">7</a>), $\theta$ solving $K'(\theta)=a/m$ for
the first failure point $a$. Pseudo-random numbers come from a seeded
PCG64 generator (not cryptographically secure).

# Experimental design

Protocol and hypotheses H0–H6 were frozen in a public commit before any
experiment. E1: noise level ($q=257$, $m=256$, CBD$(\eta)$, $\eta=1..8$,
and variance-matched discrete Gaussians). E2: threshold crossing
($\mathrm{CBD}(2)$, $q=257$, $m=8..512$) and dimension via
$m=\lceil1.1(n+1)\log_2q\rceil$, $n=8..256$. E3a: modulus with fixed
absolute noise; E3b: modulus with fixed $\mathrm{sd}(S)/q=0.08$. E4:
uniform, CBD, discrete and rounded Gaussian noise with identical
variances $\{2,4,10\}$ ($m=128$). E5: all approximations on 136
configurations, and per-key DFR for 1000 keys per $\eta$. E6: importance
sampling, 8 configurations $\times$ 50 replicates $\times10^5$ samples.
E7–E9: geometric illustrations, NTT benchmarks and a toy Module-LWE
demonstration (educational). E10: robustness (independent seeds, sample
sizes, a full end-to-end implementation, a pure-Python reference, parity
and threshold cases). Monte Carlo sample sizes were fixed in advance as
$\lceil400/p\rceil$ (capped at $2\times10^7$), giving about 10% relative
precision.

# Results

## Noise, dimension and modulus

Table <a href="#tab:e1" data-reference-type="ref"
data-reference="tab:e1">1</a> and
Figure <a href="#fig:e1" data-reference-type="ref"
data-reference="fig:e1">1</a> show $\mathrm{DFR}_{\mathrm{avg}}$ rising
from $1.8\times10^{-15}$ to $4.6\times10^{-3}$ as $\mathrm{Var}(e)$
grows from $0.5$ to $4$; at equal variance the discrete Gaussian gives a
slightly larger DFR than CBD. Below the threshold ($m\le31$ for
$\mathrm{CBD}(2)$, $q=257$) the DFR is exactly zero; at $m=32$ it is
$3.4\times10^{-49}$ (Table <a href="#tab:e2" data-reference-type="ref"
data-reference="tab:e2">2</a>,
Figure <a href="#fig:e2" data-reference-type="ref"
data-reference="fig:e2">2</a>). With fixed absolute noise the DFR
collapses with $q$ (from $0.13$ at $q=97$ to $10^{-690}$ at $q=4093$),
whereas with fixed $\mathrm{sd}(S)/q$ it is essentially constant
($1.840$–$1.843\times10^{-3}$;
Figure <a href="#fig:e3" data-reference-type="ref"
data-reference="fig:e3">3</a>).

<div id="tab:e1">

| law          | $\mathrm{Var}(e)$ | exact DFR            | MC failures/$N$ | Wilson 95%                                   |
|:-------------|------------------:|:---------------------|----------------:|:---------------------------------------------|
| CBD(1)       |               0.5 | $1.79\times10^{-15}$ |               — | —                                            |
| DG(0.707817) |               0.5 | $5.27\times10^{-15}$ |               — | —                                            |
| CBD(2)       |                 1 | $1.84\times10^{-8}$  |               — | —                                            |
| DG(1)        |                 1 | $2.11\times10^{-8}$  |               — | —                                            |
| CBD(3)       |               1.5 | $4.13\times10^{-6}$  |               — | —                                            |
| DG(1.22474)  |               1.5 | $4.30\times10^{-6}$  |               — | —                                            |
| CBD(4)       |                 2 | $6.49\times10^{-5}$  |     357/6161318 | \[$5.22\times10^{-5}$, $6.43\times10^{-5}$\] |
| DG(1.41421)  |                 2 | $6.60\times10^{-5}$  |     442/6057966 | \[$6.65\times10^{-5}$, $8.01\times10^{-5}$\] |
| CBD(5)       |               2.5 | $3.48\times10^{-4}$  |     407/1148595 | \[$3.22\times10^{-4}$, $3.90\times10^{-4}$\] |
| DG(1.58114)  |               2.5 | $3.51\times10^{-4}$  |     437/1138994 | \[$3.49\times10^{-4}$, $4.21\times10^{-4}$\] |
| CBD(6)       |                 3 | $1.08\times10^{-3}$  |      387/368672 | \[$9.50\times10^{-4}$, $1.16\times10^{-3}$\] |
| DG(1.73205)  |                 3 | $1.09\times10^{-3}$  |      386/366956 | \[$9.52\times10^{-4}$, $1.16\times10^{-3}$\] |
| CBD(7)       |               3.5 | $2.47\times10^{-3}$  |      398/161937 | \[$2.23\times10^{-3}$, $2.71\times10^{-3}$\] |
| DG(1.87083)  |               3.5 | $2.48\times10^{-3}$  |      410/161484 | \[$2.31\times10^{-3}$, $2.80\times10^{-3}$\] |
| CBD(8)       |                 4 | $4.61\times10^{-3}$  |       393/86698 | \[$4.11\times10^{-3}$, $5.00\times10^{-3}$\] |
| DG(2)        |                 4 | $4.62\times10^{-3}$  |       388/86544 | \[$4.06\times10^{-3}$, $4.95\times10^{-3}$\] |

E1: exact key-averaged DFR and Monte Carlo (main runs) for $q=257$,
$m=256$. MC was not run where it would need more than $2\times10^7$
trials.

</div>

<figure id="fig:e1">
<img src="../figures/fig01_dfr_vs_noise.png" />
<figcaption>E1: DFR vs noise.</figcaption>
</figure>

<figure id="fig:e2">
<img src="../figures/fig02_dfr_vs_dimension.png" />
<figcaption>E2: threshold crossing and dimension.</figcaption>
</figure>

<figure id="fig:e3">
<img src="../figures/fig03_dfr_vs_modulus.png" />
<figcaption>E3: modulus with fixed absolute noise (left) and fixed
relative noise (right).</figcaption>
</figure>

<div id="tab:e2">

| $m$ | $mB$ | $\log_{10}$ DFR       |
|----:|-----:|:----------------------|
|   8 |   16 | $-\infty$ (exactly 0) |
|  16 |   32 | $-\infty$ (exactly 0) |
|  24 |   48 | $-\infty$ (exactly 0) |
|  28 |   56 | $-\infty$ (exactly 0) |
|  30 |   60 | $-\infty$ (exactly 0) |
|  31 |   62 | $-\infty$ (exactly 0) |
|  32 |   64 | $-48.47$              |
|  33 |   66 | $-45.98$              |
|  34 |   68 | $-44.17$              |
|  36 |   72 | $-41.35$              |
|  40 |   80 | $-37.25$              |
|  48 |   96 | $-31.75$              |
|  64 |  128 | $-25.09$              |
|  96 |  192 | $-18.03$              |
| 128 |  256 | $-14.16$              |
| 192 |  384 | $-9.97$               |
| 256 |  512 | $-7.74$               |
| 384 |  768 | $-5.41$               |
| 512 | 1024 | $-4.21$               |

E2: threshold crossing, $\mathrm{CBD}(2)$ ($B=2$), $q=257$, $M^\ast=63$.

</div>

## Accuracy of approximations (E5)

Table <a href="#tab:approx" data-reference-type="ref"
data-reference="tab:approx">3</a> summarises
$\log_{10}(\text{approximation}/\text{exact})$ over 129 configurations
with $\mathrm{DFR}>0$. The normal approximation underestimates
everywhere (median factor $10^{-0.14}$); its error explodes just above
the threshold (8–10 orders of magnitude at $m=32$–$40$). The saddlepoint
approximation is within 10% at 94.6% of points (median error 0.35%), but
its error reaches 61% at $m=34$. Chernoff bounds stay within a factor
41; Hoeffding bounds are off by up to 158 orders of magnitude
(Figure <a href="#fig:approx" data-reference-type="ref"
data-reference="fig:approx">4</a>).

<div id="tab:approx">

| method              | median |    min |     max | within $\pm10\%$ |
|:--------------------|-------:|-------:|--------:|-----------------:|
| normal              | -0.138 | -53.34 |   -0.02 |            16.3% |
| normal, cont. corr. | -0.069 | -52.91 |   +0.00 |            42.6% |
| saddlepoint (LR)    | +0.002 |  +0.00 |   +0.42 |            94.6% |
| Chernoff bound      | +0.998 |  +0.00 |   +1.61 |             0.8% |
| Hoeffding bound     | +5.119 |  +0.89 | +158.25 |             0.0% |

E5: $\log_{10}$ ratio of approximation (or bound) to exact DFR.

</div>

<figure id="fig:approx">
<img src="../figures/fig06_approximation_error.png" />
<figcaption>E5: approximation error (left) and looseness of upper bounds
(right).</figcaption>
</figure>

## Noise shape at equal variance (E4)

At equal variance, uniform noise gives the smallest DFR and the discrete
Gaussian the largest at 28 of 30 grid points, with differences up to 1.6
orders of magnitude at margin $9\,\mathrm{sd}$
(Figure <a href="#fig:dist" data-reference-type="ref"
data-reference="fig:dist">5</a>). Discrete and rounded Gaussians differ
by at most 0.5% in DFR.

<figure id="fig:dist">
<img src="../figures/fig04_noise_distribution_comparison.png" />
<figcaption>E4: laws with equal variance and their DFR relative to the
discrete Gaussian.</figcaption>
</figure>

## Per-key variation (E5b)

Table <a href="#tab:perkey" data-reference-type="ref"
data-reference="tab:perkey">4</a> and
Figure <a href="#fig:perkey" data-reference-type="ref"
data-reference="fig:perkey">6</a>: the average DFR is dominated by rare
weak keys. For $\eta=1$ the median key has
$\mathrm{DFR}(e)\approx5.5\times10^{-33}$ against an average of
$1.8\times10^{-15}$, and the mean over 1000 sampled keys is only
$8\times10^{-4}$ of the exact average.

<div id="tab:perkey">

| $\eta$ | $\mathrm{DFR}_{\mathrm{avg}}$ | median $\mathrm{DFR}(e)$ | 99% quantile         | CV \[boot. 95%\]    | sample mean / exact |
|-------:|:------------------------------|:-------------------------|:---------------------|:--------------------|:--------------------|
|      1 | $1.79\times10^{-15}$          | $5.53\times10^{-33}$     | $5.99\times10^{-20}$ | 22.4 \[13.4, 31.4\] | 0.000836            |
|      2 | $1.84\times10^{-8}$           | $1.08\times10^{-14}$     | $2.64\times10^{-8}$  | 16.2 \[10.2, 21.5\] | 0.209               |
|      3 | $4.13\times10^{-6}$           | $4.84\times10^{-10}$     | $5.43\times10^{-5}$  | 15.6 \[9.0, 20.0\]  | 1.19                |
|      4 | $6.49\times10^{-5}$           | $1.33\times10^{-7}$      | $1.43\times10^{-3}$  | 7.0 \[5.7, 8.2\]    | 0.764               |
|      5 | $3.48\times10^{-4}$           | $4.62\times10^{-6}$      | $6.00\times10^{-3}$  | 10.0 \[4.3, 11.9\]  | 0.911               |
|      6 | $1.08\times10^{-3}$           | $3.30\times10^{-5}$      | $0.0202$             | 5.8 \[4.1, 7.1\]    | 0.902               |
|      7 | $2.47\times10^{-3}$           | $1.29\times10^{-4}$      | $0.0439$             | 4.1 \[3.2, 4.7\]    | 1.05                |
|      8 | $4.61\times10^{-3}$           | $3.20\times10^{-4}$      | $0.0688$             | 3.6 \[3.1, 4.0\]    | 0.892               |

Per-key DFR over 1000 keys ($q=257$, $m=256$, CBD$(\eta)$).

</div>

<figure id="fig:perkey">
<img src="../figures/fig11_per_key_dfr.png" />
<figcaption>Per-key DFR: distribution (left) and coefficient of
variation (right).</figcaption>
</figure>

## Monte Carlo and importance sampling (E1–E3, E6)

Main Monte Carlo runs agree with exact values
(Figure <a href="#fig:mc" data-reference-type="ref"
data-reference="fig:mc">7</a>); 86 of 89 Wilson intervals cover the
exact value. One run (E3b, $q=3079$) was rejected after Holm correction;
a post-hoc diagnostic with three fresh runs of $2\times10^6$ trials and
a rigorously bounded recomputation confirmed the exact value, so we
attribute it to sampling variation. Thirty pilot runs of $10^4$ trials
observed zero failures although the DFR is positive; for these only a
rule-of-three upper bound is reported (Hanley and Lippman-Hand 1983).
Importance sampling (Table <a href="#tab:is" data-reference-type="ref"
data-reference="tab:is">5</a>,
Figure <a href="#fig:is" data-reference-type="ref"
data-reference="fig:is">8</a>) has overall coverage 0.9475 (binomial
test against 0.95: $p=0.82$) and per-sample variance reductions from
$3.6\times10^{3}$ to $7.4\times10^{13}$.

<figure id="fig:mc">
<img src="../figures/fig05_exact_vs_empirical.png" />
<figcaption>Monte Carlo estimates vs exact values (95% Wilson
intervals).</figcaption>
</figure>

<div id="tab:is">

| $\chi$ | $m$ | $q$ | exact DFR            | coverage | var. reduction     | rel. s.e. |
|:-------|----:|----:|:---------------------|---------:|:-------------------|:----------|
| CBD(4) | 256 | 521 | $1.67\times10^{-15}$ |     0.94 | $7.0\times10^{13}$ | 0.93%     |
| CBD(1) | 256 | 257 | $1.79\times10^{-15}$ |     0.98 | $7.4\times10^{13}$ | 0.87%     |
| CBD(2) | 192 | 257 | $1.08\times10^{-10}$ |     0.96 | $1.4\times10^{9}$  | 0.81%     |
| CBD(4) | 256 | 389 | $1.96\times10^{-9}$  |     0.96 | $7.9\times10^{7}$  | 0.80%     |
| CBD(2) | 256 | 257 | $1.84\times10^{-8}$  |     0.90 | $9.5\times10^{6}$  | 0.76%     |
| CBD(2) | 384 | 257 | $3.88\times10^{-6}$  |     0.92 | $5.4e+04$          | 0.69%     |
| CBD(3) | 256 | 257 | $4.13\times10^{-6}$  |     0.96 | $5e+04$            | 0.70%     |
| CBD(4) | 256 | 257 | $6.49\times10^{-5}$  |     0.96 | $3.6e+03$          | 0.65%     |

E6: importance sampling, 50 replicates $\times10^5$ samples per
configuration.

</div>

<figure id="fig:is">
<img src="../figures/fig07_rare_event_estimator.png" />
<figcaption>E6: variance reduction and interval coverage.</figcaption>
</figure>

## NTT and the bridge to ML-KEM (E8, E9)

In pure Python, NTT-based negacyclic multiplication overtakes schoolbook
multiplication between $n=64$ and $n=128$ and is about 16 times faster
at $n=1024$ (Figure <a href="#fig:ntt" data-reference-type="ref"
data-reference="fig:ntt">9</a>). For $q=3329$ only 256-th roots of unity
exist (17 has order 256), so a full negacyclic NTT of length 256 is
impossible; our incomplete transform with 128 quadratic factors agrees
with schoolbook multiplication on all tests, but was *not* checked
against FIPS 203 test vectors. A toy Module-LWE scheme (E9) showed no
failures in 200 trials per setting, with noise variances matching the
prediction $\sigma^2+2kN\sigma^4$ to within a few percent.

<figure id="fig:ntt">
<p><img src="../figures/fig08_ntt_runtime.png" alt="image" /><img
src="../figures/fig09_ntt_speedup.png" alt="image" /></p>
<figcaption>E8: runtime and speed-up (pure Python; only scaling is
meaningful).</figcaption>
</figure>

# Statistical analysis and hypotheses

Hypotheses were frozen before the experiments; verdicts follow the
pre-registered wording (`reports/HYPOTHESIS_RESULTS.md`). **H0** (exact
threshold): supported. **H1** (normal approximation underestimates in
the moderate tail and overestimates near the support bound): *partially
supported* — underestimation everywhere, but no overestimation for
positive DFR. **H2a** (Hoeffding exponentially loose): supported.
**H2b** (Chernoff only sub-exponentially loose): supported by the
pre-registered criterion, growth law inconclusive. **H3** (saddlepoint
error $<10\%$ away from the support bound): *refuted* (5 of 127 points).
**H4** (per-key CV grows as DFR falls): supported as a trend (Spearman
$\rho=-0.98$), not strictly monotone; the refutation sentence of H4
contained a drafting error, documented as an amendment. **H5**
(equal-variance ordering uniform $<$ CBD $<$ discrete Gaussian):
*refuted as stated* at 2 of 30 points in the bulk of the distribution.
**H6** (importance sampling coverage and efficiency): supported.

# Independent verification

76 unit, property, differential and exhaustive tests pass, with 96.5%
statement coverage. The exact DFR equals brute-force enumeration over
all $(e,r,\mu)$ for six small parameter sets; decoders, the region lemma
and the threshold theorem were checked exhaustively for $4\le q<1500$.
Hand-written mutation testing first killed 16 of 20 mutants; the four
survivors exposed real gaps (among them an untested vectorised decoder),
which were closed (final score 20/20). All verification was performed by
the same AI system that wrote the code; independent human review remains
outstanding.

# Discussion

The main lesson is not that standard approximations are bad — the
saddlepoint approximation is excellent away from the extreme tail — but
that their errors are largest exactly where cryptographic DFRs live:
near the edge of the support of the accumulated noise, relative to its
standard deviation. There the normal approximation can be wrong by ten
orders of magnitude and the saddlepoint approximation by tens of
percent, while exact computation is cheap at toy size. A second lesson
concerns estimands: the key-averaged DFR is dominated by rare keys, so
averaging over a modest sample of keys can underestimate it by orders of
magnitude, and Monte Carlo under one fixed key estimates a different
quantity. Both observations are consistent with what the literature on
concrete keys reports for Kyber (Fang, Wang, and Zhao 2022; D’Anvers et
al. 2019), but our numbers concern only Regev’s subset-sum scheme.

# Limitations

Toy parameters only (no security); one scheme with subset-sum
randomness, whose noise structure differs from ML-KEM; approximations
are measured, not proved; per-key sampling misses rare keys; the FFT
path used for E3b has a heuristic error estimate (cross-checked with a
rigorous path); pure-Python timings; the incomplete NTT is not checked
against official vectors; pre-registration wording was imperfect for H1,
H4 and H5; recent literature was read mostly at abstract level; no
formal verification; and code, tests and audit were produced by the same
AI system.

# Reproducibility

All code, raw data (write-once), metadata with seeds and git commits,
and figure scripts are in the accompanying package. `make test`,
`make experiments`, `make figures` and `make paper` reproduce
everything; the root seed is 20261130, with independent streams derived
via `numpy.random.SeedSequence`.

# Conclusion

Exact ground truth at small parameters is a cheap and sharp instrument
for judging DFR estimation methods. In Regev’s scheme the saddlepoint
approximation and Chernoff bounds behave well except near the
perfect-correctness threshold; the normal approximation and Hoeffding
bounds do not. Two-sided importance sampling is unbiased with nominal
coverage. These are methodological findings for a toy scheme;
transferring them to ML-KEM requires separate analysis.

# Data availability

Raw and processed data, with SHA-256 checksums, are in `data/` of the
research package (to be deposited by the author; no public deposit has
been made yet).

# Code availability

Source code (MIT licence proposed) is in `src/`, `reference/`,
`experiments/` and `tests/`.

# AI usage disclosure

An AI assistant (Claude, Anthropic) performed most of this work:
literature search and summaries, mathematical derivations, all code and
tests, running the experiments, the statistical analysis, the figures
and the text of this manuscript. The author defined the project, set its
rules and approved the research direction. Every claim still requires
verification by the author; see `AI_CONTRIBUTION_LOG.md`.

# Author contributions

M.U.: conceptualisation, project rules, approval of the protocol,
responsibility for verification and for any submission. AI assistant
(not an author): see the disclosure above.

# Acknowledgements

The research directions of this project were inspired by informal
suggestions received in private correspondence from a researcher in
lattice cryptography (named only with permission). This does not imply
endorsement of the work.

# Appendix: additional figure

<figure>
<img src="../figures/fig10_lattice_geometry.png" />
<figcaption>E7: geometric illustration of rounding to the nearest
lattice point under noise, and the exact decoding regions on <span
class="math inline">ℤ<sub>17</sub></span>. This is an illustration, not
an exact model of the scheme.</figcaption>
</figure>

<div id="refs" class="references csl-bib-body hanging-indent">

<div id="ref-ADPS2016" class="csl-entry">

Alkim, Erdem, Léo Ducas, Thomas Pöppelmann, and Peter Schwabe. 2016.
“<span class="nocase">Post-quantum Key Exchange - A New Hope</span>.” In
*25th USENIX Security Symposium, Pp. 327-343*.
<https://eprint.iacr.org/2015/1092>.

</div>

<div id="ref-AG2007" class="csl-entry">

Asmussen, Søren, and Peter W. Glynn. 2007.
*<span class="nocase">Stochastic Simulation: Algorithms and
Analysis</span>*. Springer, Stochastic Modelling; Applied Probability
57. <https://doi.org/10.1007/978-0-387-69033-9>.

</div>

<div id="ref-Kyber2021spec" class="csl-entry">

Avanzi, Roberto, Joppe Bos, Léo Ducas, Eike Kiltz, Tancrède Lepoint,
Vadim Lyubashevsky, John M. Schanck, Peter Schwabe, Gregor Seiler, and
Damien Stehlé. 2021. “<span class="nocase">CRYSTALS-Kyber: Algorithm
Specifications and Supporting Documentation (version 3.01)</span>.” NIST
PQC Round 3 submission.
<https://pq-crystals.org/kyber/data/kyber-specification-round3-20210131.pdf>.

</div>

<div id="ref-BLLSSS2018" class="csl-entry">

Bai, Shi, Tancrède Lepoint, Adeline Roux-Langlois, Amin Sakzad, Damien
Stehlé, and Ron Steinfeld. 2018. “<span class="nocase">Improved Security
Proofs in Lattice-Based Cryptography: Using the
R<span class="nocase">é</span>nyi Divergence Rather than the Statistical
Distance</span>.” *Journal of Cryptology 31(2):610-640*.
<https://doi.org/10.1007/s00145-017-9265-9>.

</div>

<div id="ref-Banaszczyk1993" class="csl-entry">

Banaszczyk, Wojciech. 1993. “<span class="nocase">New bounds in some
transference theorems in the geometry of numbers</span>.” *Mathematische
Annalen 296(4):625-635*. <https://doi.org/10.1007/BF01445125>.

</div>

<div id="ref-BKLSS2025" class="csl-entry">

Barbosa, Manuel, Matthias J. Kannwischer, Thing-han Lim, Peter Schwabe,
and Pierre-Yves Strub. 2025. “<span class="nocase">Formally Verified
Correctness Bounds for Lattice-Based Cryptography</span>.” In *ACM CCS
2025, Pp. 156-169*. <https://doi.org/10.1145/3719027.3765218>.

</div>

<div id="ref-BGPT2019" class="csl-entry">

Bhattacharya, Sauvik, Oscar Garcia-Morchon, Rachel Player, and Ludo
Tolhuizen. 2019. “<span class="nocase">Achieving secure and efficient
lattice-based public-key encryption: the impact of the secret-key
distribution</span>.” Cryptology ePrint Archive, Paper 2019/389.
<https://eprint.iacr.org/2019/389>.

</div>

<div id="ref-BS2020" class="csl-entry">

Bindel, Nina, and John M. Schanck. 2020. “Decryption Failure Is More
Likely After Success.” In *PQCrypto 2020, LNCS 12100, Pp. 206-225*.
<https://doi.org/10.1007/978-3-030-44223-1_12>.

</div>

<div id="ref-Kyber2018" class="csl-entry">

Bos, Joppe, Léo Ducas, Eike Kiltz, Tancrède Lepoint, Vadim Lyubashevsky,
John M. Schanck, Peter Schwabe, Gregor Seiler, and Damien Stehlé. 2018.
“CRYSTALS - Kyber: A CCA-Secure Module-Lattice-Based KEM.” In *IEEE
EuroS&p 2018*. <https://doi.org/10.1109/EuroSP.2018.00032>.

</div>

<div id="ref-BCD2001" class="csl-entry">

Brown, Lawrence D., T. Tony Cai, and Anirban DasGupta. 2001.
“<span class="nocase">Interval Estimation for a Binomial
Proportion</span>.” *Statistical Science 16(2):101-133*.
<https://doi.org/10.1214/ss/1009213286>.

</div>

<div id="ref-Cam2026" class="csl-entry">

Cam, Julien. 2026. “<span class="nocase">An efficient Failure
Probability Estimator for LWE-based encryption, and application to
IBE</span>.” Cryptology ePrint Archive, Paper 2026/2751 (ISC 2026).
<https://eprint.iacr.org/2026/2751>.

</div>

<div id="ref-CK2026" class="csl-entry">

Chen, Lei, Christopher Kadlec, et al. 2026.
“<span class="nocase">Probabilistic modeling of decryption-failure
bounds in CRYSTALS-Kyber under the post-quantum threat model</span>.”
*Machine Learning: Science and Technology 7(1)*.
<https://doi.org/10.1088/2632-2153/ae3f75>.

</div>

<div id="ref-CP1934" class="csl-entry">

Clopper, C. J., and E. S. Pearson. 1934. “<span class="nocase">The use
of confidence or fiducial limits illustrated in the case of the
binomial</span>.” *Biometrika 26(4):404-413*.
<https://doi.org/10.1093/biomet/26.4.404>.

</div>

<div id="ref-CT1965" class="csl-entry">

Cooley, James W., and John W. Tukey. 1965. “<span class="nocase">An
algorithm for the machine calculation of complex Fourier series</span>.”
*Mathematics of Computation 19:297-301*.
<https://doi.org/10.1090/S0025-5718-1965-0178586-1>.

</div>

<div id="ref-KyberSecEst" class="csl-entry">

CRYSTALS-Kyber team. 2023. “<span class="nocase">security-estimates:
kyber_failure.py (failure-probability script)</span>.” Software
repository referenced by the IETF draft draft-cfrg-schwabe-kyber-03.
<https://datatracker.ietf.org/doc/html/draft-cfrg-schwabe-kyber-03>.

</div>

<div id="ref-DGJNVV2019" class="csl-entry">

D’Anvers, Jan-Pieter, Qian Guo, Thomas Johansson, Alexander Nilsson,
Frederik Vercauteren, and Ingrid Verbauwhede. 2019.
“<span class="nocase">Decryption Failure Attacks on IND-CCA Secure
Lattice-Based Schemes</span>.” In *PKC 2019, LNCS 11443, Pp. 565-598*.
<https://doi.org/10.1007/978-3-030-17259-6_19>.

</div>

<div id="ref-DRV2020" class="csl-entry">

D’Anvers, Jan-Pieter, Mélissa Rossi, and Fernando Virdia. 2020.
“<span class="nocase">(One) Failure Is Not an Option: Bootstrapping the
Search for Failures in Lattice-Based Encryption Schemes</span>.” In
*EUROCRYPT 2020, LNCS 12107, Pp. 3-33*.
<https://doi.org/10.1007/978-3-030-45727-3_1>.

</div>

<div id="ref-DVV2019" class="csl-entry">

D’Anvers, Jan-Pieter, Frederik Vercauteren, and Ingrid Verbauwhede.
2019. “<span class="nocase">The Impact of Error Dependencies on
Ring/Mod-LWE/LWR Based Schemes</span>.” In *PQCrypto 2019, Pp. 103-115*.
<https://doi.org/10.1007/978-3-030-25510-7_6>.

</div>

<div id="ref-FLZ2026" class="csl-entry">

Fang, Boyue, Songlin Li, and Yunlei Zhao. 2026.
“<span class="nocase">Decryption-Failure Rate with Multidimensional
Lattice Decoders: Unified Framework, Theory Refinement, and More
Accurate Evaluation</span>.” Cryptology ePrint Archive, Paper 2026/1924.
<https://eprint.iacr.org/2026/1924>.

</div>

<div id="ref-FWZ2022" class="csl-entry">

Fang, Boyue, Weize Wang, and Yunlei Zhao. 2022.
“<span class="nocase">Tight Analysis of Decryption Failure Probability
of Kyber in Reality</span>.” In *ICICS 2022 (ePrint 2022/212)*.
<https://doi.org/10.1007/978-3-031-15777-6_9>.

</div>

<div id="ref-GPV2008" class="csl-entry">

Gentry, Craig, Chris Peikert, and Vinod Vaikuntanathan. 2008.
“<span class="nocase">Trapdoors for hard lattices and new cryptographic
constructions</span>.” In *STOC 2008, Pp. 197-206*.
<https://doi.org/10.1145/1374376.1374407>.

</div>

<div id="ref-HLH1983" class="csl-entry">

Hanley, James A., and Abby Lippman-Hand. 1983. “If Nothing Goes Wrong,
Is Everything All Right? Interpreting Zero Numerators.” *JAMA
249(13):1743-1745*. <https://doi.org/10.1001/jama.1983.03330370053031>.

</div>

<div id="ref-Hoeffding1963" class="csl-entry">

Hoeffding, Wassily. 1963. “<span class="nocase">Probability Inequalities
for Sums of Bounded Random Variables</span>.” *Journal of the American
Statistical Association 58(301):13-30*.
<https://doi.org/10.1080/01621459.1963.10500830>.

</div>

<div id="ref-HHK2017" class="csl-entry">

Hofheinz, Dennis, Kathrin Hövelmanns, and Eike Kiltz. 2017.
“<span class="nocase">A Modular Analysis of the Fujisaki-Okamoto
Transformation</span>.” In *TCC 2017, LNCS 10677, Pp. 341-371*.
<https://doi.org/10.1007/978-3-319-70500-2_12>.

</div>

<div id="ref-LS2015" class="csl-entry">

Langlois, Adeline, and Damien Stehlé. 2015.
“<span class="nocase">Worst-case to average-case reductions for module
lattices</span>.” *Designs, Codes and Cryptography 75(3):565-599*.
<https://doi.org/10.1007/s10623-014-9938-4>.

</div>

<div id="ref-LP2011" class="csl-entry">

Lindner, Richard, and Chris Peikert. 2011. “<span class="nocase">Better
Key Sizes (and Attacks) for LWE-Based Encryption</span>.” In *CT-RSA
2011, LNCS 6558, Pp. 319-339*.
<https://doi.org/10.1007/978-3-642-19074-2_21>.

</div>

<div id="ref-LN2016" class="csl-entry">

Longa, Patrick, and Michael Naehrig. 2016.
“<span class="nocase">Speeding up the Number Theoretic Transform for
Faster Ideal Lattice-Based Cryptography</span>.” In *CANS 2016, LNCS
10052, Pp. 124-139*. <https://doi.org/10.1007/978-3-319-48965-0_8>.

</div>

<div id="ref-LR1980" class="csl-entry">

Lugannani, Robert, and Stephen Rice. 1980. “<span class="nocase">Saddle
point approximation for the distribution of the sum of independent
random variables</span>.” *Advances in Applied Probability
12(2):475-490*. <https://doi.org/10.2307/1426607>.

</div>

<div id="ref-LPR2010" class="csl-entry">

Lyubashevsky, Vadim, Chris Peikert, and Oded Regev. 2010.
“<span class="nocase">On Ideal Lattices and Learning with Errors over
Rings</span>.” In *EUROCRYPT 2010, LNCS 6110, Pp. 1-23 (Journal Version:
J. ACM 60(6):43, 2013)*. <https://eprint.iacr.org/2012/230>.

</div>

<div id="ref-LS2019" class="csl-entry">

Lyubashevsky, Vadim, and Gregor Seiler. 2019. “NTTRU: Truly Fast NTRU
Using NTT.” *IACR Transactions on Cryptographic Hardware and Embedded
Systems 2019(3):180-201*.
<https://doi.org/10.13154/tches.v2019.i3.180-201>.

</div>

<div id="ref-MR2007" class="csl-entry">

Micciancio, Daniele, and Oded Regev. 2007.
“<span class="nocase">Worst-case to average-case reductions based on
Gaussian measures</span>.” *SIAM Journal on Computing 37(1)*.
<https://doi.org/10.1137/S0097539705447360>.

</div>

<div id="ref-MW2017" class="csl-entry">

Micciancio, Daniele, and Michael Walter. 2017.
“<span class="nocase">Gaussian Sampling over the Integers: Efficient,
Generic, Constant-Time</span>.” In *CRYPTO 2017 (Part II), LNCS 10402,
Pp. 455-485*. <https://doi.org/10.1007/978-3-319-63715-0_16>.

</div>

<div id="ref-FIPS203" class="csl-entry">

National Institute of Standards and Technology. 2024.
“Module-Lattice-Based Key-Encapsulation Mechanism Standard.” Federal
Information Processing Standards Publication FIPS 203.
<https://doi.org/10.6028/NIST.FIPS.203>.

</div>

<div id="ref-Pollard1971" class="csl-entry">

Pollard, John M. 1971. “<span class="nocase">The fast Fourier transform
in a finite field</span>.” *Mathematics of Computation 25(114):365-374*.
<https://doi.org/10.1090/S0025-5718-1971-0301966-0>.

</div>

<div id="ref-Regev2009" class="csl-entry">

Regev, Oded. 2009. “<span class="nocase">On lattices, learning with
errors, random linear codes, and cryptography</span>.” *Journal of the
ACM 56(6), Article 34*. <https://doi.org/10.1145/1568318.1568324>.

</div>

<div id="ref-Regev2010survey" class="csl-entry">

———. 2010. “<span class="nocase">The Learning with Errors Problem
(Invited Survey)</span>.” In *25th IEEE Conference on Computational
Complexity (CCC 2010), Pp. 191-204*.
<https://cims.nyu.edu/~regev/papers/lwesurvey.pdf>.

</div>

<div id="ref-Sadowsky1996" class="csl-entry">

Sadowsky, John S. 1996. “<span class="nocase">On Monte Carlo Estimation
of Large Deviations Probabilities</span>.” *Annals of Applied
Probability 6(2):399-422*.
<https://projecteuclid.org/download/pdf_1/euclid.aoap/1034968137>.

</div>

<div id="ref-Seiler2018" class="csl-entry">

Seiler, Gregor. 2018. “<span class="nocase">Faster AVX2 optimized NTT
multiplication for Ring-LWE lattice cryptography</span>.” Cryptology
ePrint Archive, Paper 2018/039. <https://eprint.iacr.org/2018/039>.

</div>

<div id="ref-SLZ2024" class="csl-entry">

Shao, Mingyao, Yuejun Liu, Yongbin Zhou, et al. 2024.
“<span class="nocase">On the Security of LWE-based KEMs under Various
Distributions: A Case Study of Kyber</span>.” Cryptology ePrint Archive,
Paper 2024/1979. <https://eprint.iacr.org/2024/1979>.

</div>

<div id="ref-Siegmund1976" class="csl-entry">

Siegmund, David. 1976. “<span class="nocase">Importance Sampling in the
Monte Carlo Study of Sequential Tests</span>.” *Annals of Statistics
4(4):673-684*. <https://doi.org/10.1214/aos/1176343541>.

</div>

<div id="ref-WWJ2024" class="csl-entry">

Wang, Lin, Yang Wang, and Huiwen Jia. 2024. “<span class="nocase">On
Accuracy of Testing Decryption Failure Rate for Encryption Schemes under
the LWE Assumption</span>.” *IET Information Security, Vol. 2024*.
<https://doi.org/10.1049/2024/2786399>.

</div>

<div id="ref-Wilson1927" class="csl-entry">

Wilson, Edwin B. 1927. “<span class="nocase">Probable Inference, the Law
of Succession, and Statistical Inference</span>.” *Journal of the
American Statistical Association 22(158):209-212*.
<https://doi.org/10.1080/01621459.1927.10502953>.

</div>

<div id="ref-Xiao2026" class="csl-entry">

Xiao, Yuyang. 2026. “<span class="nocase">Decryption Failures in NGCC
Lattice KEMs: Correlated Blocks, Omitted Compression Noise, and Failure
Boosting under a Query Cap</span>.” Cryptology ePrint Archive, Paper
2026/2250. <https://eprint.iacr.org/2026/2250>.

</div>

<div id="ref-Zhou2026" class="csl-entry">

Zhou, Guoqing, Lin Wang, Yue Cao, Baosheng Huang, Sen Hou, and Dawu Gu.
2026. “<span class="nocase">Refined Evaluation Methods of Decryption
Failure Rate in Lattice-Based Public-Key Encryption with Message
Encoding</span>.” Cryptology ePrint Archive, Paper 2026/1350.
<https://eprint.iacr.org/2026/1350>.

</div>

</div>
