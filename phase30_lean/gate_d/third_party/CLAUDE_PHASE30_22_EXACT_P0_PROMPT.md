# Phase 30.22 — Exact P0 Formal Verification and Acceptance Hardening

Продовжуй Phase 30 на новій локальній гілці від 46ce23d035350e6a4c9b8ff77a9320948406a2b6. Не змінюй базові файли попередніх комітів і старі теореми без окремого документованого виправлення. No push, no publication, no external messages. Спочатку прочитай PHASE30_LEAN_ACCEPTANCE_AUDIT.md, наявні Phase30Formal модулі, revision 3 та exact P0 evidence (56/56). Якщо матеріали відсутні, назви їх і не реконструюй емпіричні дані.

## Gate A — відтворюваність
1. Lean 4.15.0, pinned toolchain. Зібрати базу з чистого checkout. Зафіксувати версії, SHA-256, exit codes та warnings. Якщо змінюєш toolchain, обґрунтуй і збережи базовий run окремо.
2. Виправити README/REPORT: lake-manifest.json наявний у ZIP, packages=[]; узгодити документацію. Синхронізувати M4 з E1.
3. scripts/check.sh: fail-closed для помилок команд і сканування (grep exit 1 = відсутність збігів, 0 = знайдено, >1 = помилка). Не пропускати перевірку доведень; #print axioms кожного основного та допоміжного theorem; машинно відхиляти будь-що поза propext, Classical.choice, Quot.sound. Не використовувати sorry, admit, native_decide, власні axioms, extern або implemented_by. Відокремити TEST ONLY.
4. Надати самодостатній Git bundle або повний ланцюжок базових bundle з prerequisite, доказ git bundle verify, клонування у порожній каталог, git fsck, і джерельну звірку SHA-256 ZIP vs checkout. Не називати інкрементний bundle самодостатнім.

## Gate B — математична специфікація Corollary 7

Спочатку буквально транскрибувати твердження Cor. 7 базової ревізії та його гіпотези. Зіставити із загальним IID-варіантом нижче (якщо є відмінності — документувати, не підміняти оригінал).

Нехай q≥4; одно-coordinate finite noise distribution представлений списком пар (e_i,w_i) з e_i:Int, w_i:Nat, W=sum_i w_i>0. Повторні значення представляють окремі атоми; не втрачай кратності. Для незалежних координат довжини m загальна маса W^m. Познач c_i=cent(q,e_i), u_i=max(c_i,0), v_i=max(-c_i,0). Формальний generating function (або скінченні коефіцієнти):

G(X,Y)=sum_i w_i X^{u_i}Y^{v_i}.

T1-M дає DFRnum=0 iff U<L and V<Lm для 0<a<b. Тоді
P0num = sum_{u=0}^{L-1} sum_{v=0}^{Lm-1} [X^uY^v]G^m,
P0=P0num/W^m.

Залишитися в Lean core, якщо можливо: формалізуй чисельники та позитивні знаменники; не заявляй, що ℚ/ℝ формалізовані, якщо їх немає. Використовуй скінченні списки/масиви/функції з доведенням, а не тестовий перебір як доказ.

## Gate C — необхідні формальні леми
- allMasks: довести Nodup або унікальність за позиціями, якщо потрібна для семантичного мосту; нормування і 0≤DFRnum≤2b^m, позитивність знаменника.
- Побудова IID-weighted keys (m=0: єдиний порожній ключ маси 1), індуктивний масовий закон W^m, скінченна mass-функція; нульові ваги/дублікат атомів не виключати без потреби.
- T1M_zero_iff: DFRnum=0 iff U<L ∧ V<Lm, за чинними гіпотезами.
- Коефіцієнти G^m через індуктивну згортку з ясною специфікацією, довести відповідність масі ключів з точними U,V.
- Точна truncated DP: початковий стан (0,0)=1, рекурентний перехід з невід'ємними інкрементами. Довести, що відкидання u≥L або v≥Lm не може знищити жодного шляху до внутрішнього прямокутника.
- Теорема exact_P0_num: рівність маси ключів із DFRnum=0 і суми обмежених коефіцієнтів; довести P0num≤W^m. У разі формалізації раціонального ділення окремо довести normalized exact_P0. Вказати scope q≥4, m≥0, positive rational selector probability, незалежний IID finite distribution. Без mB≤h.
- Спеціалізація до шуму revision 3, якщо його розподіл і гіпотези відповідають IID. Якщо там є інша модель, не заявляти відповідність без окремого доказу.

## Gate D — numerical verification (TEST ONLY)
56/56 архівних P0: перерахувати точними цілими/раціональними числами, зберегти input provenance, точний numerator/denominator, порівняння з попереднім exact CSV та bounds. Відокремити formal equality від прив'язки CSV-конфігурацій до моделі. Для малих доменів порівняти DP з незалежним повним перебором keys/masks; тести q mod 4, q=4/5, m=0, дублікати, нульові ваги, centered ties, wide integer support, threshold edges, mB>h. Ніяких float для exact comparison. Не вважати F08–F09 закритими лише через ці перевірки.

## Gate E — вихідні артефакти
- PHASE30_22_EXACT_P0.zip, повні Lean sources, Acceptance.lean, regression tests, scripts, logs.
- PHASE30_22_FORMAL_REPORT_UK.md, оновлена FORMAL_OBLIGATIONS_MATRIX.csv, REMAINING_BLOCKERS.md, AI_CONTRIBUTION_LOG.md, SHA256SUMS.txt.
- P0 exact CSV з 56 рядками (якщо джерела доступні), незалежні тести, повний recovery bundle, diff/commit hashes.
- Розмежувати CHECKED (Lean kernel), PARTIAL, TEST ONLY, OPEN, BLOCKED. Якщо solver або toolchain недоступні, зафіксувати це; не стверджувати PASS.
- Не заявляти новизни, end-to-end Regev LWE, ML-KEM, готовності до публікації або проходження H0–H5. C03/F03, асимптотики і numerical bridge залишати OPEN/BLOCKED до фактичного доведення. Зупинитися після Gate E та передати ChatGPT на незалежний аудит.
