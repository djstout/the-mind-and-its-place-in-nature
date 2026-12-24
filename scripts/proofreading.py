"""Corrections to the reconciled text (proofreading/reconciled.md), each checked on the scan.

PROOFREADING: (PDF page, text as reconciled, text as printed). Each old text must occur exactly once on its page, and
the new keeps its count of lines (layout.py goes by line number).

These are words every reading got wrong the same way, so the vote could not see them, and the book's obvious
misprints (listed in proofreading/book-errors.md and in the note on the text).
"""

PROOFREADING = [
    # symbols and subscripts the readings broke up, each read on the scan
    (114, "cadz ‘i qucEstio. ^ Hence", "cadit quæstio.) Hence"),
    (144, "b ^ and b. ^. Let", "b₁ and b₂. Let"), (144, "s-^ and s ^ _ ^. But", "s₁ and s₂. But"),
    (179, "shade r, inheres", "shade r₁ inheres"), (179, "shade r ^ inheres", "shade r₂ inheres"),
    (179, "place s, at the time t”. And", "place s₁ at the time t”. And"), (179, "place ^ 2 ^ ^ the time", "place s₂ at the time"),
    (179, "shade rg inheres", "shade r₂ inheres"), (179, "place s, at the time t”. But", "place s₁ at the time t”. But"),
    (144, "areas b ^ and b ^", "areas b₁ and b₂"),
    (198, "sensa s, ^ s ^ ^... etc.", "sensa s₁, s₂, . . . etc."),
    (288, "\n• What right", "\n“What right"),
    (307, "ż. e., each", "i.e., each"),
    (364, "sub-group (á) which", "sub-group (a′) which"),
    (420, "owned by B ^. If", "owned by B₂. If"),
    (447, "Perception into _ ^ ^ / Jl,.. Ijltrqs £ ectij [ej _ _ aJid _ 4 < ^) _ 5. eB. suojJS;",
     "Perception into (a) Introspective, and (b) Sensuous;"),
    (474, "lines ab, á ‘b, a “b, which", "lines ab, a′b, a″b, which"),
    (474, "along ba, bá, and ba”;", "along ba, ba′, and ba″;"), (474, "if x ^ be", "if xξ be"),
    (474, "\nbx’, and bx “. Suppose", "\nbx′, and bx″. Suppose"),
    (419, "\nS / s Mnemic Mass, S’s Mnemic", "\nS₁’s Mnemic Mass, S₂’s Mnemic"),
    (420, "one of B,’ s experiences", "one of B₁’s experiences"),
    (426, "events in B / s mental", "events in B₄’s mental"),
    (479, "conditions r ^, r ^,\n... r „, such", "conditions c₁, c₂,\n... cₙ, such"),
    (485, "Suppose that ^ j\n... r, i are", "Suppose that c₁\n... cₙ are"),
    (533, "\n₺ which is", "\np which is"),
    (541, "probability of h, be", "probability of h₁ be"),
    (541, "of / i. ^, then, even though h, explains", "of h₂, then, even though h₁ explains"),
    (541, "better than / i. >, it", "better than h₂, it"),
    (585, "non • causal", "non-causal"),
    (603, "the events e, and\nejs; ^, and e,, both", "the events e_{A} and\ne_{B}; e_{A} and e_{B} both"),
    (603, "and e, has, whilst", "and e_{A} has, whilst"),
    (618, "(e. g •,", "(e.g.,"),
    (649, "two things •", "two things:"),
    (658, "forms a ^ by and a ^ b ^", "forms a₁ b₁ and a₂ b₂"),
    # Chapter I's motto: the readings turned its apostrophes and closing quotes
    (15, "“She’s a rum ‘un is Natur’,” said Mr Squeers..\nNatur ‘is more easier conceived than described. “",
     "“She’s a rum ’un is Natur’,” said Mr Squeers....\n“Natur’ is more easier conceived than described.”"),
    (127, "BODY AND MIND iii\n", "\n"),
    # subscripts and symbols, which the readings took apart (each line checked on the scan)
    (70, "like CH, and C, H, in", "like CH₃ and C₆H₅ in"),
    (132, "effect AA,, of", "effect AA₁, of"), (132, "A, is sufficient by itself to produce A, and", "A₁ is sufficient by itself to produce A₂ and"),
    (420, "minds B, and B₂.", "minds B₁ and B₂."), (420, "B, and not to that", "B₁ and not to that"),
    (420, "Masses of B, and B,", "Masses of B₁ and B₂"),
    (422, "that B, claims", "that B₁ claims"), (422, "with B2.", "with B₂."), (423, "owned by B, and", "owned by B₁ and"),
    (458, "by p-^ and p. ^ respectively, we might denote by P12 the", "by p₁ and p₂ respectively, we might denote by p₁₂ the"),
    (458, "loses / ^ and gains /., under", "loses p₁ and gains p₂ under"),
    (459, "lose / a ancl acquire / i.", "lose p₂ and acquire p₁."), (459, "characteristic p ^ i as well as", "characteristic p₂₁ as well as"),
    (459, "/ j2-Iri other cases", "p₁₂. In other cases"),
    (460, "teristic P, up to", "teristic p₁ up to"), (460, "non-casual characteristic", "non-causal characteristic"),
    (460, "\nT which belongs", "\nπ which belongs"), (460, "\nT1, whilst", "\nπ₁, whilst"), (460, "form tt ^.", "form π₂."),
    (460, "determinable is always", "determinable π is always"), (460, "determinates 71 and T2 are", "determinates π₁ and π₂ are"),
    (479, "about c ^... cₙ", "about c₁ . . . cₙ"),
    (485, "c, is followed by c, after", "c₁ is followed by c₂ after"), (485, "interval / ^ g,... and", "interval t₁₃, . . . and"),
    (485, "interval tin, e follows", "interval t₁ₙ, e follows"), (485, "when c ^... c ^ have", "when c₁ . . . cₙ have"),
    (491, "Let us call these events ^ j, e ^ j ^... ^ „, and", "Let us call these events e₁, e₂ . . . eₙ, and"),
    (491, "(e₁, e₂... eₙ)", "(e₁, e₂ . . . eₙ)"),
    (492, "that e •.. em are", "that e₁ . . . eₘ are"), (492, "as e \\... e \\ n, whilst ^, „ + i... e ^ are", "as e′₁ . . . e′ₘ, whilst eₘ₊₁ . . . eₙ are"),
    (492, "R (e′₁.. ém, E)", "R (e′₁ . . . e′ₘ, E)"), (492, "of e \\... e ‘^,", "of e′₁ . . . e′ₘ,"),
    (492, "e “Ei... e’ j; ^,. It", "e″_{E1} . . . e″_{Em}. It"), (492, "now R instead", "now R_{E} instead"),
    (492, "of the events e ^\n... ^ „; it", "of the events e₁\n. . . eₙ; it"),
    (492, "form Rg (/ ‘j5i... e” E, n), assuming", "form R_{E} (e″_{E1} . . . e″_{Em}), assuming"),
    (574, "S₁... S, sit", "S₁ . . . Sₙ sit"), (574, "C,... Cm", "C₁ . . . Cₘ"),
    (659, "event e. ^ is", "event e₂ is"), (659, "istic 0,. This", "istic θ₁. This"),
    (659, "characteristic > / r ^; but", "characteristic ψ₁; but"), (659, "of y, by e₁", "of ψ₁ by e₁"),
    (659, "to e ^ _. Now", "to e₂. Now"), (659, "of 0, by e, might", "of θ₁ by e₁ might"),
    (659, "determine e. ^. It", "determine e₂. It"), (659, "of e, is the occurrence of an event e, with", "of e₂ is the occurrence of an event e₁ with"),
    (659, "characteristic 0, and", "characteristic θ₁ and"), (659, "\ni / ^ j. Secondly", "\nψ₁. Secondly"),
    (659, "by e, of e, was causally irrelevant to e, and", "by e₁ of θ₁ was causally irrelevant to e₂ and"),
    (659, "acteristic Y, was", "acteristic ψ₁ was"), (659, "\nThis might be true", "\ne₂. This might be true"),
    (337, "past perceptualsituation.\nThismemory-judgment has no moreclaim toinfallibility",
          "past perceptual situation.\nThis memory-judgment has no more claim to infallibility"),   # tightly set lines
    (340, "usingthis as thebasis formemory-", "using this as the basis for memory-"),   # a tightly set line
    (418, "Iwill now show this indetail.", "I will now show this in detail."),   # a tightly set line
    (527, "what we do\nknow to be false", "what we do\nnot know to be false"),   # misprint: "not" dropped                         # the running head, its page number read as iii
    # the carboxyl group, set as a small formula within the line (figure 11, an inline image)
    (90, "in the grouping\nis known to give a compound\nOH", "in the grouping {inline 11} is known to give a compound\n\n"),
]

CORRECTIONS_1927 = []      # none: no later printing is followed
