# Overleaf edit list: Best-of-K paper

**For:** a browser-use agent editing the Overleaf project of the paper "Picking the Better Robot Attempt with a
Demonstration-Trained Predicate Classifier".

**Starting point:** the project as it was first uploaded from `overleaf_upload.zip` (the skeleton with red `[TODO: ...]`
notes). These edits fill in every TODO. Apply them in order.

## Rules
0. Work in Overleaf's **Code Editor** (toggle at the top of the editor), not the Visual Editor.
1. Change only what an item says. Do not reword, reflow or "fix" any other text, and never edit `numbers.tex` or any file
   in `tables/`.
2. To find text, click inside the editor and use Overleaf's search (Ctrl+F / Cmd+F). Search for a short, distinctive
   part of the first line. Searching across line breaks does not work, so search for one line at a time.
3. Before replacing, check that the text you found matches what the item shows. If you cannot find it, or it differs
   (the author may have edited it already), **skip the item and note its number**. Do not guess.
4. To replace a passage, select it from its first character to its last, delete it, and paste the replacement exactly
   as shown in the code block (without the ``` fences). Keep the backslashes, braces and `%` signs exactly as shown.
5. Recompile (the green **Recompile** button) after finishing each file. If the compile shows an error, undo your last
   paste (Ctrl+Z / Cmd+Z), re-check it against this list, and paste again.
6. At the end, report: items done, items skipped (with numbers and why), and any compile errors or warnings about
   undefined references or citations.

## Step 0: upload three figures
In the file tree, open the `figs` folder, click **Upload**, and upload these files (keep the names exactly):

| File | Local path |
|---|---|
| `pipeline.pdf` | `/Users/achu9972/Documents/BestOfK_final_report/03_paper_skeleton/figs/pipeline.pdf` |
| `qualitative.pdf` | `/Users/achu9972/Documents/BestOfK_final_report/03_paper_skeleton/figs/qualitative.pdf` |
| `kcurve_paired.pdf` | `/Users/achu9972/Documents/BestOfK_final_report/03_paper_skeleton/figs/kcurve_paired.pdf` |

After uploading, the `figs` folder should hold six PDFs: `arms`, `detector`, `kcurve`, `kcurve_paired`, `pipeline`,
`qualitative`.

---

## File: `main.tex`
Open `main.tex` in the file tree.

### 1. Title block: author and date
Find this exact text:

```latex
\author{Lukas Moroz\\ \todo{course, department, date}}
\date{}
```

Replace the whole passage with:

```latex
\author{Lukas Moroz}
\date{December 2026}
```

---

## File: `refs.bib`
Open `refs.bib` in the file tree.

### 2. pi0.5 entry: remove the VERIFY note
Find this exact text:

```latex
  journal = {arXiv preprint arXiv:2504.16054},
  year    = {2025},
  note    = {VERIFY author list}
```

Replace the whole passage with:

```latex
  journal = {arXiv preprint arXiv:2504.16054},
  year    = {2025}
```

### 3. RoboMonkey entry: replace with the verified CoRL 2025 version
Find the passage that **starts** with:

```latex
@article{kwok2025robomonkey,
```

and **ends** with:

```latex
}
```

(7 lines in total. Select from the start of the first line through the end of the last line.)

Replace the whole passage with:

```latex
@inproceedings{kwok2025robomonkey,
  title     = {{RoboMonkey}: Scaling Test-Time Sampling and Verification for Vision-Language-Action Models},
  author    = {Kwok, Jacky and Agia, Christopher and Sinha, Rohan and Foutter, Matt and Li, Shulu and Stoica, Ion and Mirhoseini, Azalia and Pavone, Marco},
  booktitle = {Conference on Robot Learning (CoRL)},
  series    = {Proceedings of Machine Learning Research},
  volume    = {305},
  year      = {2025},
  note      = {arXiv:2506.17811}
}
```

### 4. Agia et al. entry: replace the VERIFY note with the arXiv id
Find this exact text:

```latex
  note      = {VERIFY}
```

Replace the whole passage with:

```latex
  note      = {arXiv:2410.04640}
```

### 4b. Add two new entries at the very end of `refs.bib`
Go to the last line of the file, add one empty line, and paste:

```latex
@article{bai2025openpicomet,
  title   = {Openpi Comet: Competition Solution For 2025 {BEHAVIOR} Challenge},
  author  = {Bai, Junjie and Chao, Yu-Wei and Chen, Qizhi and Gu, Jinwei and Kim, Moo Jin and Li, Zhaoshuo and others},
  journal = {arXiv preprint arXiv:2512.10071},
  year    = {2025},
  note    = {Code: \url{https://github.com/mli0603/openpi-comet}}
}

@inproceedings{ma2023vip,
  title     = {{VIP}: Towards Universal Visual Reward and Representation via Value-Implicit Pre-Training},
  author    = {Ma, Yecheng Jason and Sodhani, Shagun and Jayaraman, Dinesh and Bastani, Osbert and Kumar, Vikash and Zhang, Amy},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2023},
  note      = {arXiv:2210.00030}
}
```

---

## File: `sections/01_introduction.tex`
Open `sections/01_introduction.tex` in the file tree.

### 5. Replace the Phase 1 TODO with the motivation paragraph
Find this exact text:

```latex
\todo{1 short paragraph: how this project got here -- Phase 1 found that a demonstration-trained verifier ranks
predicate states well but its thresholds do not transfer across tasks, which motivates a ranking use (choose between
attempts) rather than a thresholded one (stop when done). See 01_PROJECT_RECAP.md, Phase 1.}
```

Replace the whole passage with:

```latex
This project began as an attempt to build exactly such a verifier and use it to decide when a task is done. In
earlier development experiments, a classifier trained on demonstration frames recognized whether a door or drawer is
\pred{open} well on tasks it had not seen (balanced accuracy 0.88 against 0.57 for a baseline that uses only elapsed
time, with thresholds chosen on other tasks). For \pred{inside} and \pred{toggled\_on} it still ranked states
reasonably (AUROC 0.77--0.86), but a threshold chosen on other tasks did not transfer (balanced accuracy 0.55--0.70),
and a rule that stops a rollout at the first predicted completion fired falsely on most episodes. A verifier that ranks
well but is poorly calibrated is a poor stopping rule, but it may still be a good \emph{selector}: choosing among
attempts at the same scene needs only relative scores. That observation motivates the study reported here.
```

### 6. Related work, success-detection paragraph: replace the monitors sentence and the TODO
Find this exact text:

```latex
Runtime monitors flag failing rollouts from policy statistics~\citep{agia2024unpacking}.
\todo{add 1--2 more: e.g. LIV / VIP-style learned visual rewards, RoboVQA success questions -- verify and add to refs.bib}
```

Replace the whole passage with:

```latex
Visual representations pre-trained on human video can also supply dense,
goal-conditioned rewards for unseen robot tasks~\citep{ma2023vip}, and runtime monitors flag failing rollouts of
generative policies from the consistency and progress of their outputs~\citep{agia2024unpacking}.
```

---

## File: `sections/02_methodology.tex`
Open `sections/02_methodology.tex` in the file tree.

### 7. Tasks and score: add two sentences after the equation
Find this exact text:

```latex
where $o$ ranges over the options. We use the evaluator's value of $q$ as ground truth throughout.
```

Replace it with (the found text is kept at the start and new text follows):

```latex
where $o$ ranges over the options. We use the evaluator's value of $q$ as ground truth throughout. Two features of
\cref{eq:q} matter later. An atom that is already true at reset never earns credit: in the lunch-box task the fridge
is closed at reset in every episode, so \pred{not open(fridge)} contributes nothing to $q$ and the highest $q$ short of
success is $5/6$. And $q$ is a maximum over options, of which sorting vegetables has 27 and collecting children's toys
has 2.
```

### 8. Best-of-K paragraph: replace the TODO
Find this exact text:

```latex
\todo{Why this formulation suits: only within-scene ranking is needed, which
sidesteps the threshold-transfer failure seen in Phase 1; the score is the benchmark's own.}
```

Replace the whole passage with:

```latex
This formulation suits a demonstration-trained classifier for two reasons. The
selector only has to rank attempts at the same scene, so it needs relative scores rather than a threshold that
transfers across tasks, which is the property that failed in our earlier experiments (\cref{sec:intro}). And the
quantity being maximized is the benchmark's own score, not a success definition we constructed.
```

### 9. Approach overview: replace the subsection (adds the pipeline figure)
Find this exact text:

```latex
\subsection{Approach overview and why it suits}
\todo{2--3 sentences + pipeline figure. Key argument: BDDL goals decompose success into atoms; simulator state gives
free per-frame labels on demonstrations; a single small head on frozen vision-language features serves every task and
predicate; nothing from rollouts is used for training.}
```

Replace the whole passage with:

```latex
\subsection{Approach overview}
\Cref{fig:pipeline} summarizes the approach. BDDL goals decompose success into atoms, and the simulator state
recorded with each demonstration gives free per-frame labels for those atoms. A single small head on frozen
vision-language features serves every task and predicate, so one model can score any task whose goal uses predicates
it has seen. Nothing from the policy's rollouts is used for training or for choosing thresholds.

\begin{figure}[t]
\centering
\includegraphics[width=\linewidth]{figs/pipeline.pdf}
\caption{Pipeline. Top: the classifier is trained on demonstration frames labeled from simulator state. Bottom: at
selection time it scores the goal atoms of each attempt on head-camera crops, the calls are combined into an estimate
of $q$, and the attempt with the highest estimate is submitted.}
\label{fig:pipeline}
\end{figure}
```

### 10. Data pipeline: replace the TODO with four paragraphs
Find the passage that **starts** with:

```latex
\todo{From 01_PROJECT_RECAP.md Phases 1--2: (1) compute BDDL predicates (open, inside, toggled\_on) from recorded
```

and **ends** with:

```latex
never used. Counts per predicate: \cref{tab:classifier} (appendix).}
```

(7 lines in total. Select from the start of the first line through the end of the last line.)

Replace the whole passage with:

```latex
\paragraph{Labels.} For every demonstration frame we evaluate BDDL predicates (\pred{open}, \pred{inside},
\pred{toggled\_on} and five others) from the recorded simulator state. Camera frames and state rows are not
synchronized in the recordings: correlating image motion with base and joint motion over lags of $-5$ to $+5$ rows
gave the best match at a lag of $-2$ in all eight episodes checked, so frame $f$ is labeled with state row $f{-}2$.
The correlation peaks are shallow, so rows whose label changes within rows $f{-}3$ to $f{-}1$ are flagged as
ambiguous. We did not establish the cause of the lag.

\paragraph{Crops.} Each object's 3D bounding box is projected into the head camera. For an atom over two objects the
crop is the union of the item's and the container's boxes, padded by the larger of 8 pixels and 25\% of its longer
side, and clipped to the $720\times720$ image; the crop is then resized to $384\times384$ without preserving its aspect
ratio. A training row is emitted only if the item's projected box is at least 8 pixels and the container's at least 20
pixels on its shorter side.

\paragraph{Flags, not labels.} Visibility, occlusion and closeness to a predicate's decision boundary are stored as
flags. Rows flagged as not visible or as occluded by a nearby object are dropped from training; all other flagged
rows are kept with their simulator label.

\paragraph{Task coverage.} Fourteen tasks are reserved and never used. Because every Best-of-K task with an
\pred{inside} goal hinges on that predicate, we built \pred{inside} labels for every remaining task with an
\pred{inside} goal. The 3D models used when the demonstrations were recorded were not published for most tasks, so
labels were computed with the current asset release and every fallback was logged; a task was kept only if every goal
object ends inside a goal container on the demonstration's last frame. The final training set covers \NTrainTasks{}
tasks and 1{,}263{,}233 usable labeled crops; \pred{inside} labels cover \ClsInsideTasks{} of these tasks
(\cref{tab:classifier}, appendix).
```

### 11. Predicate classifier: replace the body of the subsection
Find the passage that **starts** with:

```latex
The classifier takes an image crop and a natural-language rendering of an atom (for example, ``the apple is inside
```

and **ends** with:

```latex
No rollout data are used for training or thresholds.
```

(8 lines in total. Select from the start of the first line through the end of the last line.)

Replace the whole passage with:

```latex
The classifier takes an image crop and a natural-language rendering of an atom (for example, ``the apple is inside
the lunch box'') and outputs a logit. Both are embedded with a frozen SigLIP encoder~\citep{zhai2023siglip}; our
primary encoder is \texttt{so400m}, chosen before any rollout results, and \texttt{base} is a secondary comparison. A
single MLP head, shared by all eight predicates in the training data, maps the L2-normalized image embedding, the text
embedding and their elementwise product to a logit; the predicate enters only through the text. The head has 256
hidden units and is trained with AdamW (learning rate $10^{-3}$, batch 256) on a class-weighted binary cross-entropy
loss. Each encoder's configuration was selected by its own leave-one-task-out run: dropout 0.2, weight decay 0.01 and
20 epochs for \texttt{so400m}, and dropout 0.5, weight decay $10^{-4}$ and 20 epochs for \texttt{base}. The deployed
head is refit on all usable rows. One threshold per predicate is chosen to maximize balanced accuracy on pooled
out-of-task predictions from ten task-grouped folds. No rollout data are used for training or thresholds.

The rollout queries use the same templates as training: ``the \{item\} is inside the \{container\}'', ``the \{object\}
is open'' and ``the \{object\} is turned on'', with object category names. Instance numbers never enter the text, so
the classifier cannot tell two instances of the same category apart by their query; this matters for the two
bookcases of collecting children's toys (\cref{sec:atoms}).
```

### 12. Localization: replace the subsection body
Find the passage that **starts** with:

```latex
In the main experiments we crop objects using their projected 3D bounding boxes from simulator poses and treat an atom
```

and **ends** with:

```latex
rollouts were collected.
```

(5 lines in total. Select from the start of the first line through the end of the last line.)

Replace the whole passage with:

```latex
In the main experiments we crop objects using their projected 3D bounding boxes from simulator poses, with the same
union-and-padding rule as in training, and treat an atom as visible on a frame when both projected boxes meet the size
minimums and both objects are 0.2--8\,m from the camera (\emph{oracle localization}). Depth is not logged, so
occlusion is not detected. As a deployable alternative we use OWLv2~\citep{minderer2023owlv2}, which then chooses both
the crops and the frames on which an atom counts as visible. Its prompts are the nouns of each atom's query; for each
noun we keep the single highest-scoring box above a score threshold $\tau$, and an atom is visible on a frame only if
both of its nouns are detected. The crop is the padded union of the two boxes, as before. We fixed $\tau=0.01$ on a
separate grounding development set before these rollouts were collected. Because one box is kept per noun,
identical instances (the three soda cans of the trash task) share one crop. To limit cost the detector runs on every
ninth saved frame plus the first ten, the last thirty and the final frame of each attempt.
```

### 13. From frames to an estimate of q: replace the first paragraph
Find the passage that **starts** with:

```latex
For each atom we form a start call (majority vote over the visible frames among the first ten) and an end call. Our
```

and **ends** with:

```latex
and we take the maximum over options. The selector submits the attempt with the highest estimate, splitting ties evenly.
```

(6 lines in total. Select from the start of the first line through the end of the last line.)

Replace the whole passage with:

```latex
For each atom we form a start call and an end call. The start call is a strict majority vote over the visible frames
among the first ten; an atom with no visible frame there is called unsatisfied. Our \emph{proposed} end rule takes a
strict majority vote over the atom's last ten frames on which it is visible, and also counts the atom as satisfied if
it is visible and called satisfied on the final frame; an atom that is never visible is called unsatisfied. A negated
atom such as \pred{not open(fridge)} uses the same \pred{open} prediction with its sense flipped.

The estimated $q$ then follows \cref{eq:q} with the classifier's calls in place of simulator truth: an atom earns
credit if it is called unsatisfied at the start and satisfied at the end, the estimate is 1 if every atom of an option
is called satisfied at the end, and we take the maximum over options. The selector submits the attempt with the highest
estimate, splitting ties evenly. In practice the start condition rarely binds: at the start the robot seldom has the
goal objects in view, and most atoms have no visible frame among the first ten (all 420 collecting atoms and 333 of
the 360 lunch-box atoms). The estimate is therefore close to the share of an option's atoms called satisfied at the
end. It can also credit an atom that true $q$ cannot, such as the already-closed fridge.
```

---

## File: `sections/03_experiments.tex`
Open `sections/03_experiments.tex` in the file tree.

### 14. Benchmark and policy: add the openpi-comet citation and the cost sentence
Find this exact text:

```latex
evaluation harness, and the openpi-comet $\pi_{0.5}$ checkpoint \texttt{pi05-b1kpt50-cs32}~\citep{intelligence2025pi05}
\todo{cite openpi-comet}, which replans every 32 steps. Attempts at a scene are independent runs from the same initial
scene instance (public\_test instances 301--320).
```

Replace the whole passage with:

```latex
evaluation harness, and the openpi-comet $\pi_{0.5}$ checkpoint
\texttt{pi05-b1kpt50-cs32}~\citep{intelligence2025pi05,bai2025openpicomet}, which replans every 32 steps. Attempts at
a scene are independent runs from the same initial scene instance (public\_test instances 301--320). A single
attempt takes up to a few hours of simulation (2--2.5 hours for one toys attempt), which is why $K$ and the number of
scenes per task are small.
```

### 15. Arms and metrics: add metric justification and all-tie scenes
Find this exact text:

```latex
the share of scenes where the pick has the highest true $q$. Secondary: accuracy of end-of-episode atom calls against
simulator truth.
```

Replace the whole passage with:

```latex
the share of scenes where the pick has the highest true $q$. We use $q$ rather than binary success because the policy
almost never succeeds (\cref{tab:data}): success rates are zero on three of the six tasks, so success alone cannot
separate the arms. The gap closed normalizes the gain by how much there was to gain at each task. Secondary: accuracy,
recall and specificity of end-of-episode atom calls against simulator truth. In some scenes all three attempts have
the same true $q$ (\LunchTies{} of 20 scenes for lunch box, \ToysTies{} for toys, \TrashTies{} for trash, \SortTies{} of 10 for sorting and
\CollTies{} for collecting, and \RadioTies{} of 20 for radio); no selector can do better than Random there, but these scenes stay in the averages.
```

### 16. Experiments: replace the TODO with the E1-E5 table and control definitions
Find the passage that **starts** with:

```latex
\paragraph{Experiments.} \todo{List as E1--E5, one sentence each, each tied to a question:
```

and **ends** with:

```latex
classifier-free detector controls (both objects detected; geometry of detector boxes).}
```

(7 lines in total. Select from the start of the first line through the end of the last line.)

Replace the whole passage with:

```latex
\paragraph{Experiments.} \Cref{tab:experiments} lists the five experiments, the question each answers and its status.
All share the same primary attempts and differ only in what the selector sees.

\begin{table}[t]
\centering\small
\begin{tabular}{@{}lp{0.2\linewidth}p{0.46\linewidth}p{0.17\linewidth}@{}}
\toprule
 & Experiment & Question and comparison & Status \\
\midrule
E1 & Best of 3, simulator crops & Does selection beat Random? Classifier vs Random vs Perfect on the five
\pred{inside} tasks and radio. & primary \\
E2 & $K$-curve & Does the gain grow with $K$? Arms averaged over every $K$-subset of a scene's attempts, $K=1$--4
(lunch box, trash) or 1--3. & secondary \\
E3 & Controls & Where does the gain come from? On identical frames: visibility only, 2D box geometry, the
\texttt{base} encoder, and the pre-registered end rule. & secondary \\
E4 & Atom accuracy & Why does selection work or fail? End-of-episode calls against simulator truth. & secondary \\
E5 & Detector crops & Does it work without simulator poses? OWLv2 at $\tau=0.01$; then $\tau\in\{0.1,0.2,0.3\}$
and two classifier-free detector controls. & primary at $\tau=0.01$; post hoc otherwise \\
\bottomrule
\end{tabular}
\caption{Experiments. All use the three primary attempts per scene, the \texttt{so400m} encoder and the proposed end
rule unless stated otherwise.}
\label{tab:experiments}
\end{table}

The two image-free controls of E3 replace the classifier's call on each frame and keep everything else fixed.
\emph{Visibility only} calls an atom satisfied whenever its objects are visible. \emph{2D box geometry} calls
\pred{inside(item, container)} satisfied when at least half of the item's projected box lies within the container's
projected box. The detector controls of E5 are their counterparts on detector output: \emph{both detected} calls an
atom satisfied whenever both of its nouns are detected, and \emph{detector-box geometry} applies the 50\% rule to the
detector's boxes.
```

### 17. Statistics: replace the paragraph
Find this exact text:

```latex
\paragraph{Statistics.} We use the first three attempts per scene by start time. Confidence intervals are 95\% percentile
bootstrap intervals over scenes (10{,}000 resamples), and the difference Classifier$-$Random is paired within scenes.
\todo{Note what counts as primary vs post hoc (fact sheet status codes).}
```

Replace the whole passage with:

```latex
\paragraph{Statistics.} We use the first three attempts per scene by start time. Confidence intervals are 95\%
percentile bootstrap intervals over scenes (10{,}000 resamples, seed 0); attempts at a scene are not independent, so
the scene is the resampling unit, and the difference Classifier$-$Random is paired within scenes. Pre-specified
before any rollout was scored: the \texttt{so400m} encoder as primary and \texttt{base} as secondary, the
pre-registered end rule, and the detector threshold $\tau=0.01$. Chosen after seeing data: the proposed end rule and
the stricter detector thresholds. We label post hoc results as such wherever they appear.
```

---

## File: `sections/04_results.tex`
Open `sections/04_results.tex` in the file tree.

### 18. Main result: add the random best-pick comparison and the radio sentence
Find this exact text:

```latex
On trash the classifier picks a best attempt in every scene. Radio is the exception: the classifier
gives every attempt the same estimate, so the Classifier and Random arms coincide.
```

Replace the whole passage with:

```latex
On trash the classifier picks a best attempt in every scene. For comparison, a random pick lands
on a best attempt in 43--67\% of scenes on these five tasks (exploratory), against \LunchPick{}--\TrashPick{} for the
classifier. Radio is the exception: the classifier gives every attempt the same estimate, so the Classifier and Random
arms coincide, and its \RadioPick{} best-pick rate is what ties alone produce.
```

### 19. More attempts: add K=2 to 3 for the other tasks and the pointer to the paired figure
Find this exact text:

```latex
at $K=4$ on lunch box, and from \TrashKTwo{} to \TrashKFour{} on trash. The $K=3$ values from this averaging
(\LunchKThree{} and \TrashKThree{}) are close to the first-three-attempts results in \cref{tab:main}, so the main result
is not an artifact of which attempts were run first.
```

Replace the whole passage with:

```latex
at $K=4$ on lunch box, and from \TrashKTwo{} to \TrashKFour{} on trash; on toys, sorting and collecting it grows from
$K=2$ to $K=3$ (\ToysKTwo{} to \ToysKThree{}, \SortKTwo{} to \SortKThree{}, \CollKTwo{} to \CollKThree{}). The $K=3$
values from this averaging for lunch box and trash (\LunchKThree{} and \TrashKThree{}) are close to the
first-three-attempts results in \cref{tab:main}, so the main result is not an artifact of which attempts were run
first. Because scenes differ widely in absolute $q$, the per-arm intervals overlap; the paired difference, which
removes the scene effect, is shown in \cref{fig:kcurvepaired} (appendix).
```

### 20. Controls: delete the control definitions (now in Experiments)
Find this exact text:

```latex
frames (\cref{tab:controls}). \emph{Visibility only} calls an atom satisfied whenever its objects are visible.
\emph{2D box geometry} calls \pred{inside(item, container)} satisfied when at least half of the item's projected
bounding box lies within the container's projected box.
```

Replace the whole passage with:

```latex
frames (\cref{tab:controls}).
```

### 21. Controls: add the base-encoder range
Find this exact text:

```latex
The base encoder gives similar gains.
```

Replace the whole passage with:

```latex
The base encoder gives similar gains
(\CollBase{} to \ToysBase{}), so the result does not hinge on one encoder.
```

### 22. Atom-level accuracy: replace the TODO with the per-atom discussion
Find this exact text:

```latex
\todo{Discuss: collecting has high recall
but low specificity (calls items inside that are not); radio never calls ``on'' (recall \RadioRecSim{}).}
```

Replace the whole passage with:

```latex
A per-atom breakdown (exploratory)
explains the three weakest cells; \cref{fig:qualitative} shows examples.

\emph{Lunch box} has recall \LunchRecSim{}, but its five \pred{inside} atoms have recall 0.92--0.96, except the bottle
of tea (0.50; \cref{tab:lunchatoms}, appendix). Most of the shortfall comes from \pred{not open(fridge)}: only 13 of the 35 fridges that ended closed
were recognized as closed. This atom never contributes to true $q$ (\cref{sec:method}), so these misses cost the
selector little; when the classifier does call the fridge closed, the estimate gains credit that true $q$ cannot.

\emph{Collecting children's toys} has high recall (\CollRecSim{}) but low specificity (\CollSpecSim{}). Every scored
item is checked against both bookcases, and every item that ended up shelved was in the first one. Most false
positives say that an item is inside the \emph{other} bookcase: atoms naming the second bookcase are never true, yet
their specificity is as low as 0.27 for one teddy bear. The query text is identical for both bookcases (``the teddy
bear is inside the bookcase''), and a large, close bookcase can make the padded union crop cover the whole frame
(\cref{fig:qualitative}e), so the classifier has no way to tell the instances apart. Because $q$ takes the maximum over
the two options and the correct bookcase is also called, these errors hurt atom accuracy more than selection.

\emph{Radio} never calls the radio on (recall \RadioRecSim{}), even on final frames where it is on and in view
(\cref{fig:qualitative}b). The classifier's out-of-task balanced accuracy for \pred{toggled\_on} on demonstrations is
only \ClsToggledBacc{} (\cref{tab:classifier}), and success ends an episode on the step it happens, so a successful
attempt shows the radio on in a single frame. Every attempt therefore receives the same estimate.
```

### 23. Insert the qualitative-examples figure right after the atom table
Find this exact text:

```latex
\label{tab:atoms}
\end{table}
```

Replace it with (the found text is kept at the start and new text follows):

```latex
\label{tab:atoms}
\end{table}

\begin{figure*}[t]
\centering
\includegraphics[width=\linewidth]{figs/qualitative.pdf}
\caption{Examples from the logged rollout frames (exploratory). (a) Simulator-pose crop of
\pred{inside(half\_apple\_2, packing\_box)}, correctly called satisfied. (b) A radio that is on at the end of the
attempt, called off. (c) OWLv2 at $\tau=0.01$ ``detects'' both nouns of a lunch-box atom on a frame where the objects
are not in view. (d) One detector crop serves all three identical soda cans; their true states are 0/1/1 and all three
are called inside. (e) A toy that is not in the bookcase is called inside; the padded union crop is the whole frame.}
\label{fig:qualitative}
\end{figure*}
```

### 24. Detector subsection: replace the TODO with the detector-visibility rates
Find this exact text:

```latex
At this threshold the detector reports both nouns on almost every frame, so a
classifier-free control that only checks whether both objects were detected carries essentially no signal.
\todo{optional, exploratory: share of frames where both nouns are detected vs truly visible -- recompute from the frozen
detector tables before quoting; the 79--100\% vs 21--87\% figures in ONE\_PAGER.md predate the final pipeline.}
```

Replace the whole passage with:

```latex
At this threshold the detector reports both nouns on almost every frame: on
79--100\% of the frames it scores, depending on the task, against 5--87\% on which the objects are geometrically in
view (exploratory; collecting 99.5\% versus 12\%). A classifier-free control that only checks whether both objects
were detected therefore carries essentially no signal, and the classifier is shown many crops that do not contain the
objects (\cref{fig:qualitative}c).
```

### 25. Detector sweep paragraph: add the pointer to the appendix intervals and the trash detection rate
Find this exact text:

```latex
but the intervals overlap
and the threshold was chosen post hoc. Trash
stays near zero at every threshold (\TrashDetP{}, \TrashDetA{}, \TrashDetB{}, \TrashDetC{}): its three cans are
identical, so one detector crop serves all three atoms and cannot tell one can in the bin from three.
```

Replace the whole passage with:

```latex
but the intervals overlap
and the threshold was chosen post hoc (intervals in \cref{tab:detcontrols}, appendix). Trash stays near zero at every
threshold (\TrashDetP{}, \TrashDetA{}, \TrashDetB{}, \TrashDetC{}): its three cans are identical, so one detector crop
serves all three atoms and cannot tell one can in the bin from three (\cref{fig:qualitative}d); at $\tau=0.3$ both objects of
a trash atom are detected on only 0.1\% of frames.
```

### 26. Discussion and Limitations: replace both TODOs
Find the passage that **starts** with:

```latex
\todo{Organize as (1) what worked + why (ranking within a scene only needs relative scores; inside is visible in crops);
```

and **ends** with:

```latex
one policy; 10--20 scenes per task; two tasks selected because the policy made progress.}
```

(11 lines in total. Select from the start of the first line through the end of the last line.)

Replace the whole passage with:

```latex
\paragraph{What worked.} Given the right image regions, a classifier trained only on demonstrations ranks a policy's
attempts well enough to close most of the gap to the best attempt on every \pred{inside} task, and the benefit grows
with the number of attempts. Two properties make this possible. Selection needs only relative scores within a scene,
so the poor cross-task calibration we saw in earlier experiments does not matter. And whether an item is inside a
container is usually visible in a crop that contains both, so per-frame calls are accurate (0.74--0.94 with simulator
crops) whenever the objects are in view near the end.

\paragraph{What did not work, and why.} Four results qualify the claim.
\begin{itemize}
  \item \emph{Geometry is as good as the classifier.} With simulator poses, a rule that only checks whether the item's
        projected box lies inside the container's matches or beats the classifier. Poses already encode
        \pred{inside}; the classifier's value is that it recovers the same ranking from pixels, not that it adds
        information beyond the poses.
  \item \emph{State predicates that are hard to see fail.} On radio the classifier never calls the radio on, so it
        cannot separate attempts. Its \pred{toggled\_on} accuracy was already poor on demonstrations, and the success
        state appears on a single final frame.
  \item \emph{The frame rule matters and was chosen after seeing data.} The robot usually ends an attempt facing away
        from the container: in a preliminary analysis, lunch-box atoms were visible in the last ten frames only 18\% of
        the time. Under the pre-registered rule the gain shrinks everywhere and is no longer distinguishable from zero on
        sorting and collecting.
  \item \emph{No held-out-task result.} The reserved tasks we tried (shelving books, washing dishes) score $q=0$ on
        every attempt with this policy, so every selector ties and unseen-task selection could not be tested.
\end{itemize}

\paragraph{Without simulator poses.} At the detector threshold fixed in advance the gain is no longer distinguishable
from zero. The detector, not the classifier, is the bottleneck: at $\tau=0.01$ it reports both objects on almost
every frame, so the selector loses the visibility information that oracle localization supplied and the classifier
judges many crops that miss the objects; identical cans share one crop; and two bookcases or three cans cannot be
distinguished by category names. A stricter threshold restores part of the gain, but it was chosen post hoc, and on
lunch box and collecting a classifier-free detector control does as well.

\paragraph{Limitations.} Our main results use oracle localization from simulator poses. The end rule we report was
adopted after seeing data, although we report the pre-registered rule alongside it. All six tasks appear in the
classifier's training demonstrations; only the scenes and the policy's attempts are new. We evaluate one policy, on
10--20 scenes per task, and two of the six tasks were included because the policy made progress on them. Atoms that
are true at reset, such as the closed fridge, can earn estimated credit that true $q$ never gives, which adds noise to
the estimate.
```

---

## File: `sections/05_conclusion.tex`
Open `sections/05_conclusion.tex` in the file tree.

### 27. Conclusion paragraph: add the geometry caveat
Find the passage that **starts** with:

```latex
the gain grew with the number of attempts. With an off-the-shelf detector in place of simulator poses the gain was no longer distinguishable from zero at the
```

and **ends** with:

```latex
predicate classifier.
```

(5 lines in total. Select from the start of the first line through the end of the last line.)

Replace the whole passage with:

```latex
the gain grew with the number of attempts. The main caveat is that an image-free rule using the same
simulator poses does as well, so what the classifier contributes is the ability to read the goal from pixels. With an
off-the-shelf detector in place of simulator poses, the gain was no longer distinguishable from zero at the threshold
fixed in advance, and where a stricter threshold chosen afterwards restored it, classifier-free detector controls did
as well on two of the four tasks. The next step is therefore localization that knows when an object is absent and
keeps track of identical instances, not a better predicate classifier.
```

### 28. Future work: replace the TODO with the numbered list
Find the passage that **starts** with:

```latex
\paragraph{Future work.} \todo{Concrete, ranked: (1) localization that knows when an object is absent and keeps
```

and **ends** with:

```latex
last-layer fine-tuning, which helped OPEN in Phase 1.}
```

(5 lines in total. Select from the start of the first line through the end of the last line.)

Replace the whole passage with:

```latex
\paragraph{Future work.} Each item addresses a failure we observed, in order of expected impact.
\begin{enumerate}
  \item \emph{Localization that knows when an object is absent and keeps instance identities.} At its pre-chosen
        threshold the detector reports both objects on nearly every frame, and identical cans or bookcases share one
        crop or one query. Tracking objects across frames, and referring to instances by position rather than by
        category name, would address both.
  \item \emph{Better views of state predicates.} The radio's on/off state is barely visible from the head camera, and
        success ends the episode on the step it happens. A wrist camera or a short look at the goal objects before an
        attempt is submitted would give the classifier frames it can judge.
  \item \emph{Unseen tasks.} With a policy that makes progress on reserved tasks, the same protocol would test whether
        selection transfers to tasks absent from the classifier's demonstrations, which this policy did not allow.
  \item \emph{Using the estimate in the loop.} The estimate could decide when to retry, or when an attempt is good
        enough to stop sampling, rather than only which finished attempt to submit; this needs the calibration that
        failed in our earlier stopping experiments, so within-scene comparisons are the natural starting point.
  \item \emph{Fine-tuning the encoder.} In earlier development experiments, fine-tuning the last vision layers improved
        \pred{open} recognition over frozen features; it was not carried over to this classifier.
\end{enumerate}
```

---

## File: `sections/07_appendix.tex`
Open `sections/07_appendix.tex` in the file tree.

### 29. Classifier table caption: add the optimism caveat
Find this exact text:

```latex
threshold is the one used for rollouts).}
```

Replace the whole passage with:

```latex
threshold is the one used for rollouts). Each threshold is chosen on the same pooled out-of-fold predictions it is
scored on, so balanced accuracies are mildly optimistic; AUROC does not depend on the threshold.}
```

### 30. Data handling notes: add two bullets after the first one
Find this exact text:

```latex
        first option was discarded before results were read.
```

Replace it with (the found text is kept at the start and new text follows):

```latex
        first option was discarded before results were read.
  \item Training crops use object bounds from the 3D meshes, while rollout crops use the axis-aligned bounding boxes
        logged by the simulator, so box tightness differs slightly between training and rollouts.
  \item The crop code contains a rule that marks an \pred{inside} atom as not visible when it is true and its container
        is closed. Because that rule reads simulator truth, we checked it: it fires on none of the 67{,}462 scored
        \pred{inside} rows.
```

### 31. Replace the compute TODO with the exploratory-results section and the compute section
Find this exact text:

```latex
\section{Compute and reproducibility}
\todo{KOA Slurm cluster; GPU types needed by Isaac Sim; rollout cost per episode; feature extraction and scoring;
one pipeline (run\_final.sh: oracle | det | analysis) regenerates every number from frozen inputs, records code
checksums, and runs self-checks (evaluator scores, option reconstruction, reserved-task exclusion).}
```

Replace the whole passage with:

```latex
\section{Additional results (exploratory)}
\label{app:extra}
The material in this section was computed after the results were frozen, from the frozen scored outputs, and is
exploratory.

\begin{figure}[h]
\centering
\includegraphics[width=\linewidth]{figs/kcurve_paired.pdf}
\caption{$K$-curve with 95\% bootstrap bands over scenes. Top row: the three arms. Bottom row: the paired difference
Classifier$-$Random. The arm means are those of \cref{fig:kcurve}; the bands come from a fresh bootstrap (seed 0), so
their limits can differ from the frozen values in the third decimal.}
\label{fig:kcurvepaired}
\end{figure}

\begin{table}[h]
\centering\small
\begin{tabular}{lccc}
\toprule
Task & Classifier & Both detected & Detector-box geometry \\
\midrule
Lunch box & +0.115 [+0.064, +0.172] & +0.121 [+0.072, +0.175] & +0.089 [+0.033, +0.150] \\
Toys & +0.144 [+0.074, +0.226] & +0.057 [+0.008, +0.122] & +0.111 [+0.035, +0.201] \\
Trash & +0.006 [$-$0.033, +0.050]$^\dagger$ & +0.000 [$-$0.039, +0.044]$^\dagger$ & +0.006 [$-$0.033, +0.050]$^\dagger$ \\
Sorting veg. & +0.064 [+0.013, +0.118] & +0.045 [$-$0.024, +0.132]$^\dagger$ & +0.036 [$-$0.005, +0.082]$^\dagger$ \\
Collecting toys & +0.131 [+0.067, +0.193] & +0.074 [+0.014, +0.136] & +0.131 [+0.069, +0.195] \\
\bottomrule
\end{tabular}
\caption{Classifier$-$Random at the post hoc detector threshold $\tau=0.3$ for the classifier and the two
classifier-free detector controls, with 95\% bootstrap intervals. $^\dagger$: the interval includes zero. Radio is
0 for all three: for a unary atom the controls keep the classifier's call.}
\label{tab:detcontrols}
\end{table}

\begin{table}[h]
\centering\small
\begin{tabular}{lrrrrr}
\toprule
Atom & Visible at all & True at end & Recall & Specificity \\
\midrule
\pred{inside(club\_sandwich, packing\_box)} & 60 & 26 & 0.96 & 0.71 \\
\pred{inside(half\_apple\_1, packing\_box)} & 54 & 24 & 0.92 & 0.81 \\
\pred{inside(half\_apple\_2, packing\_box)} & 53 & 24 & 0.92 & 0.89 \\
\pred{inside(chocolate\_chip\_cookie, packing\_box)} & 54 & 15 & 0.93 & 0.82 \\
\pred{inside(bottle\_of\_tea, packing\_box)} & 42 & 8 & 0.50 & 0.87 \\
\pred{not open(electric\_refrigerator)} & 48 & 35 & 0.37 & 1.00 \\
\bottomrule
\end{tabular}
\caption{Lunch-box goal atoms over the 60 primary attempts (simulator crops, proposed rule). ``Visible at all'':
attempts in which the atom is visible on at least one frame.}
\label{tab:lunchatoms}
\end{table}

\section{Compute and reproducibility}
All experiments ran on the University of Hawai`i KOA cluster under Slurm. OmniGibson and
Isaac Sim need particular GPU types, so rollouts ran on the cluster's shared GPU partitions and on a dedicated node with
ten RTX A4000 GPUs; some nodes failed to render, and their episodes were re-run. Each attempt is one OmniGibson
episode with the $\pi_{0.5}$ policy served alongside; one toys attempt took 1.9--2.5 hours of wall-clock time. SigLIP
features for all training crops and rollout frames were extracted on GPUs; classifier fitting, scoring and the
bootstrap ran on CPUs.

A single pipeline script regenerates every number, table and figure in this report from frozen inputs in three stages
(oracle scoring, detector scoring, analysis). It copies the code it runs into the results folder with SHA-256
checksums and writes all reported numbers to one macro file. Sixteen self-checks pass: the evaluator's $q$ is matched
on all 344 episodes, the rebuilt options reproduce the evaluator on all 60 multi-option episodes, no reserved task
appears in the training data, every scene has three primary attempts, detector results exist for all four thresholds,
and the classifier's out-of-fold accuracy reproduces. The detector-scoring stage of the final
run took 49 minutes on 8 CPU cores.
```

---

## Final check
1. Recompile. The PDF should have no red `[TODO: ...]` text.
2. Check the log (the icon next to Recompile) for "undefined" warnings: there should be no undefined references
   (`??` in the PDF) or undefined citations (`[?]`).
3. Look at these in the PDF:
   - Methodology: a pipeline figure with two rows of boxes.
   - Experiments: a table of experiments E1-E5.
   - Results: a wide figure of five example camera crops, labelled (a)-(e).
   - Appendix: a "K-curve" figure with two rows of panels, and two new tables (detector controls; lunch-box atoms).
4. Report back as described in rule 6.

## For the author, not the agent
- Add the course name, department and anything else the course requires to the `\author{...}` line of `main.tex`.
- Numbers labelled "exploratory" in the text come from the post-freeze review (`05_review_answers/ANSWERS.md`), not from
  `numbers.tex`. Remove those sentences if the report should contain only frozen numbers.
- The abstract is about 280 words, a little over the 150-250 target.
