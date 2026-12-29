# Layered Test Architectures for Contested Autonomy

Abstract— Autonomous systems deployed in contested environments must be verified
under conditions that cannot be fully enumerated at design time. Existing test
frameworks assume a bounded operational envelope, which limits their usefulness
when the adversary adapts. This paper presents a layered test architecture that
composes model-based coverage metrics with adversarial scenario generation. The
approach was evaluated on a six-vehicle ground autonomy testbed across 412
scenario instances. Coverage of the hazard space increased from 61 percent to
94 percent while total range time fell by 38 percent relative to the scripted
baseline. The results suggest that adversarial generation can replace a
substantial fraction of scripted regression testing without loss of assurance.

Index Terms— Autonomous systems, model-based test, scenario generation, test
and evaluation, verification.

I. INTRODUCTION

Test and evaluation of autonomous systems remains a bottleneck [1]. Early
frameworks assumed bounded envelopes [2], [3]. Later work relaxed that
assumption [4]-[6] but did not address adversarial adaptation. As shown in (1),
the coverage metric is monotone. Fig. 1 shows the architecture, and Table I
reports the timings.

II. METHOD

The hazard coverage is modeled as

    C = 1 - exp(-lambda t)                                    (1)

where lambda is the hazard discovery rate. Nakamura et al. [4] derived a
similar form under different assumptions.

III. CONCLUSION

The architecture cut range time by 38 percent [7].

ACKNOWLEDGMENT

This work was supported under Contract FA8650-24-C-1234.

REFERENCES

[1] J. K. Author, "Test and evaluation of learning-enabled systems," IEEE Trans. Aerosp. Electron. Syst., vol. 60, no. 3, pp. 1102-1115, Jun. 2024, doi: 10.1109/TAES.2024.3345678.
[2] R. E. Ziemer and W. H. Tranter, Principles of Communications, 7th ed. Hoboken, NJ, USA: Wiley, 2015, pp. 88-94.
[3] A. B. Writer and C. D. Coauthor, "Bounded envelope assumptions in autonomy test," in Proc. IEEE Int. Conf. Robot. Autom. (ICRA), Yokohama, Japan, 2024, pp. 331-338.
[4] T. Nakamura, H. Sato, and K. Ito, "Adversarial scenario generation for ground autonomy," IEEE Trans. Robot., vol. 41, no. 2, pp. 455-468, Feb. 2025, doi: 10.1109/TRO.2025.3312244.
[5] IEEE Standard for Floating-Point Arithmetic, IEEE Std 754-2019, Jul. 2019.
[6] S. Turner, "Layered defense architectures for contested autonomy," Ph.D. dissertation, Dept. Elect. Comput. Eng., Univ. of Arizona, Tucson, AZ, USA, 2019.
[7] MITRE Corp. "ATT&CK matrix for enterprise." MITRE ATT&CK. https://attack.mitre.org/matrices/enterprise (accessed Aug. 12, 2026).
