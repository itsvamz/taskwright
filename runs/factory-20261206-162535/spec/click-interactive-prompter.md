# An interactive prompter with a confirm option

## Background

The InteractivePrompter class should be implemented to handle user input and confirmations in a Click application. It should convert common input responses to boolean values and handle edge cases such as invalid input and default values.

## Public API

class InteractivePrompter(abc.ABC): prompt_and_confirm(question: str, default: Any = None, confirm_message: str = 'Confirm? ', confirm_default: bool = False) -> Any

## Required behaviour

1. 'Yes' converts to True
2. 'No' converts to False
3. 'Y' converts to True
4. 'N' converts to False
5. Blank input defaults to False if confirm_default is True, otherwise it fails

## Examples

- >>> prompter = InteractivePrompter()

## Edge cases and errors

- >>> prompter.prompt_and_confirm('Is this correct?', confirm_default=True)

## Out of scope

The implementation should not rely on external libraries or system calls, and should only use Click's built-in functions and features.
