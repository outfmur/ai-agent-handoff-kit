# Stop points and forbidden actions

Write these into every round prompt, adjusted to the project. They are the part of a prompt that long sessions most often lose.

## Forbidden unless the prompt approves it in writing

- [ ] Calling a paid model or a more expensive model than the one approved.
- [ ] Network access.
- [ ] Writing to a production database.
- [ ] Reading environment files, secret files or credentials, or printing secret values.
- [ ] Logging into a hosting, admin or cloud console.
- [ ] Pushing, merging, opening or merging a pull request.
- [ ] Changing files in another lane's worktree.
- [ ] Changing protected material: frozen test sets, sealed labels, scoring rules, held-out sets.
- [ ] Drawing new samples or opening sealed evaluation material.
- [ ] Lowering an acceptance standard, or letting the program confirm its own correctness.

## Stop and ask

Stop, write down what was found, and wait when:

- [ ] the round reaches its acceptance criteria or its agreed stop boundary;
- [ ] a forbidden action above would be needed;
- [ ] the scope would have to grow beyond the prompt;
- [ ] two instructions conflict, or an instruction conflicts with an earlier ruling of the owner;
- [ ] a paid call would exceed the approved amount or the stop line;
- [ ] a pre-agreed attempt limit or evaluation limit is used up;
- [ ] the session is getting long and a fresh session should continue the work (leave a recovery note first);
- [ ] an independent reviewer session turns out to be able to read material it must not see;
- [ ] it is unclear whether some content may be shared or published.

## Words that widen scope by accident

Watch for broad phrases in a confirmation, such as "keep going", "continue until it is solved", or "adjust the method as needed". When confirming, restate the scope next to them: what is still not allowed, and where the round must stop.
