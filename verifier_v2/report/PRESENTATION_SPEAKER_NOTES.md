# Did the robot actually do it?

Use the first eight slides as one introduction that takes roughly four minutes. Let the simulator example carry the transitions from the challenge to the research question. The remaining slides explain the classifier and the results. Keep the depth of each explanation flexible for the audience.

## 1. BEHAVIOR-1K Challenge

**On slide** · 100 household tasks across seven simulated scenes.

**Say** · “BEHAVIOR-1K is a benchmark for embodied AI. The 2026 challenge focuses on 100 household tasks that ask robots to combine navigation and manipulation over an entire activity. Think of putting groceries away or picking up trash. The robot has to find things, move through the space, and interact with objects in ways that leave the environment in the right state.”

**Bridge** · “So what counts as getting the task right?” [Official challenge overview](https://behavior.stanford.edu/challenge/index.html)

## 2. Challenge Objectives

**On slide** · Complete the household task. The evaluator checks the final physical goal and awards partial credit.

**Say** · “Participants build a policy that takes onboard observations and issues robot actions. At the end, the evaluator checks which parts of the goal the robot satisfied. Think of picking up trash. If some items make it into the bin and others are left behind, the score can recognize partial progress.”

**Bridge** · “To make those long tasks learnable and comparable, the challenge gives teams a shared set of tools and recordings.” [Evaluation and Rules](https://behavior.stanford.edu/challenge/evaluation.html)

## 3. What the Challenge Provides

**On slide** · 20,000 human teleoperation demonstrations · RGB and depth · robot state and actions · task annotations · raw replay data

**Say** · “Each demonstration is a human driving the robot through a task in simulation. The release includes what the robot saw, what commands it received, and annotations about the subtasks. It also includes raw simulator recordings. Those give me two synchronized views of the same action: the camera image and a way to recover what physically happened.”

**Bridge** · “Let’s look at what the robot actually sees.” [Challenge dataset](https://behavior.stanford.edu/challenge/dataset)

## 4. Simulation Environment

**On slide** · The six-second trash placement clip, with the three-frame strip as a still fallback.

**Say** · “This is OmniGibson. The large view on the right is the robot’s head camera, and the two on the left are wrist cameras. Watch the blue can. The robot brings it to the rim and lets it go. The simulator also tracks quantities such as the can’s pose and the locations of the grippers. The robot has onboard observations like these camera images and measurements of its own motion.”

Play the clip once. Point out the can and the bin as it runs. [Six-second clip](talk_media_dec03/trash-placement-6s.mp4) · [Three-frame strip](talk_media_dec03/trash-placement-stills.png)

**Bridge** · “How does the evaluator turn that physical state into a task score?”

## 5. BDDL

**On slide** · `inside(can, bin)` · `open(fridge)` · `toggled_on(radio)`

**Say** · “BDDL is the BEHAVIOR Domain Definition Language. A predicate is a yes-or-no statement about a specific object or relationship. The trash task asks whether every target can is inside the bin. The simulator can compute a predicate from the world state it tracks. For a fridge, for example, we can read the hinge and apply the simulator’s OPEN rule. Those joint angles and object poses are privileged information. You can use them during training, while a challenge policy has to operate on onboard observations during evaluation.”

**Bridge** · “That gives us a ground-truth answer in simulation. The robot still has to infer the answer from what it can observe.” [Evaluation and Rules](https://behavior.stanford.edu/challenge/evaluation.html) · [BEHAVIOR-1K paper](https://arxiv.org/abs/2403.09227)

## 6. The Problem

**On slide** · The rim still and the question “Would you move on?”

**Say** · “Here the robot has done much of the placement motion. The can is at the rim. If the policy moves on because it reached the expected point in the sequence, it can leave the object outside and continue as though it succeeded. That makes timing a useful baseline. It also makes this frame a good example of why we want an estimate of the actual physical state.”

**Bridge** · “I turned that into a question we can test directly.” [Rim frame](talk_media_dec03/02-at-rim.png)

## 7. Research Question

**On slide** · Can a robot infer grounded physical predicates from its camera observations on a task it hasn’t trained on?

**Say** · “The main experiment asks whether a verifier learns enough from images to beat an elapsed-time baseline on a left-out task. OPEN is the first test because the simulator definition is clear and we can recover it from recordings. Then I ask how useful predictions are when you need to make a decision during policy rollouts.”

**Bridge** · “The simulator already has the answers we need to train the first part.”

## 8. Proposed Approach

**On slide** · Recorded simulator state → aligned BDDL labels → visual predicate verifier

**Say** · “I use recorded simulator state to label camera frames. A single demonstration often gives me both sides of the condition, like a closed door before a pull and an open door afterward. I can harvest those labels at scale, including around transitions that are hard to hand-label consistently. The verifier learns to answer a query about a particular object from a camera crop. For the headline experiment, the simulator also supplies that crop so I can test recognition with the object location given.”

**Bridge into architecture** · “With the supervision and the question defined, here’s what the model actually sees.”

## 9. Classifier Architecture

**On slide** · Show the architecture figure. Point to the training labels once, then trace the image and text branches into the head.

**Say** · “I start with frozen SigLIP because it already provides image and language features. The camera crop keeps the input focused on the relevant object. The query specifies the condition we want to check and gives the same architecture a way to handle different predicates. I train a small MLP to combine those features into a truth score. Freezing the encoder gives me a tractable baseline and a clean way to ask what changes when I scale or fine-tune it. The selected OPEN head also uses SigLIP’s similarities to the open and closed queries.”

**Bridge** · “The key test is whether the visual scores still work on a task left out of the fit.” [Architecture figure](talk_media_dec03/predicate-verifier.png)

## 10. Main Result

Use the per-task OPEN plot. Train on the other tasks in each development fold and compare with a baseline that sees only normalized elapsed time. The mean balanced accuracy is **.879 vs .567**, mean AUROC is **.939**, and the verifier is ahead on **23 of 24** left-out tasks. Balanced accuracy gives open and closed states equal weight. The folds share scenes and use simulator-projected crops. Save the details of threshold calibration for questions. [OPEN plot](figs/a_open_v2_per_task_v2.png) · [Methodology audit](PAPER_METHODOLOGY_AUDIT.md)

## 11. What Helped the Classifier

The larger encoder gains **+.003 balanced accuracy** and wins **14/24** folds, below the pre-registered decision rule. Fine-tuning the last four vision layers improves the OPEN v2 subset by **+.035** and the separate harder OPEN experiment by **+.174** over their respective frozen baselines. State the separate subsets rather than comparing the gains directly. [Encoder-size verdict](VERDICT.md) · [Harder OPEN fine-tune results](../model/experiments/finetune_v2/results/main/RESULTS.md)

## 12. Rollouts and Pitfalls

Return to the bin. In the 85-episode shadow cohort, switching to detector crops lowers trash INSIDE AUROC from **.706 to .662** and recall from **11.3% to 7.8%**. Explain one concrete failure: multiple cans can receive the same crop and score even if their actual states differ. Frame alignment, recording asset versions, and threshold transfer also affected results. If you have room, use the first-stop figure to show why good frame scores do not establish reliable stopping. The verifier scored recorded trajectories while the policy ran independently. [Rollout summary](ROLLOUTS_ONE_PAGE.md) · [First-stop figure](paper_rollout/first-stop-outcomes.png)

## 13. What I Plan to Finish for the Paper

Expand validated labels over more challenge tasks, train and compare a joint verifier, and complete the frozen evaluation on reserved tasks. Consolidate the offline rollout comparison around agreement with simulator success, detection delay, and false completion.

**Last line** · “The simulator gives us a way to teach the robot what success looks like. The next test is whether that estimate is reliable enough to act on.”
