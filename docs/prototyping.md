## Three Research Questions

1. Does showing the recognized mathematical expression before evaluation increase user trust and understanding?
2. Is a web-based interface more usable than a command-line interface for users who are not technically inclined?
3. Does separating manual input and handwriting input into distinct interaction modes reduce user confusion?


## Prototype Overview

I developed a set of low-fidelity functional prototypes using Python and Flask. These prototypes focused on interaction flow and feedback, not visual polish.

The prototypes included:
A command-line calculator prototype that accepts typed expressions only.
A web-based frontend prototype with two modes:
  Manual text input
  Handwriting input via image upload
  A variation of the web prototype that either:
  Displays the recognized expression before evaluation, or
  Directly displays the numerical result without showing the recognized expression.

## Experiment Playbooks

### Experiment 1: Showing Recognized Expressions vs. Direct Results

**Research Question:**  
Does showing the recognized expression increase user trust and comprehension?

**Prototype:**  
Two versions of the web interface:
- Version A: Shows the recognized expression before evaluation.
- Version B: Shows only the final numeric result.

**Script:**  
“Upload this handwritten equation image and tell me whether you feel confident in the result you receive.”

**Rules for Interaction:**
- Participants could not edit the recognized expression.
- Participants were asked to verbalize their thoughts.

**Data Collected:**
- Verbal feedback on trust and clarity
- Whether participants questioned the result
- Preference between the two versions

### Experiment 2: Command-Line vs. Web Interface

**Research Question:**  
Is a web interface more accessible than a command-line interface?

**Prototype:**  
- A CLI calculator (text-only).
- A Flask-based web calculator with the same functionality.

**Script:**  
“Compute the same expression using both interfaces and describe which one feels easier to use.”

**Rules for Interaction:**
- Same expressions used across both interfaces.
- No technical assistance provided.

**Data Collected:**
- Time to complete task
- User-reported difficulty
- Interface preference

### Experiment 3: Separate Modes vs. Combined Input

**Research Question:**  
Does separating handwritten and typed input reduce confusion?

**Prototype:**  
- Version A: One input field handling both typing and images.
- Version B: Two clearly distinct modes (manual mode and handwriting mode).

**Script:**  
“Try computing both a typed expression and a handwritten expression.”

**Rules for Interaction:**
- Participants could switch modes freely.
- Participants explained when they felt unsure.

**Data Collected:**
- Errors in interaction
- Confusion points
- Mode-switching behavior


## Takeaways

- Showing the recognized expression significantly increased user trust and reduced skepticism about incorrect results.
- The web interface was consistently preferred over the command-line interface, especially by users without programming experience.
- Separating manual and handwriting input into two distinct modes reduced confusion and made the system’s behavior more predictable. (Also better for debugging I assume)

