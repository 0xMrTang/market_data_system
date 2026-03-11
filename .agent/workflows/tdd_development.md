---
description: Test-Driven Development (TDD) Loop Workflow
---
# Test-Driven Development (TDD) Workflow

This workflow defines the standard process for building new features or modifying existing ones using the strict **Red-Green-Refactor** Test-Driven Development loop. As an agent, follow these steps meticulously when a user requests TDD.

## Step 1: 🔴 Red Phase (Write a failing test)
- **Understand Requirements**: Clarify the specific functionality the user wants to implement (e.g., preventing duplicate data insertion).
- **Create/Update Test**: Use `write_to_file`, `replace_file_content`, or `multi_replace_file_content` to write a specific test case BEFORE writing the actual implementation code.
- **Execute Test**: Use the `run_command` tool to run the test suite (e.g., `pytest`).
- **Verify Failure**: Confirm that the test fails exactly as expected. This proves the test is valid and the feature does not yet exist.

## Step 2: 🟢 Green Phase (Make the test pass)
- **Write Minimal Code**: Write the simplest, most direct code possible to make the failing test pass. Do not over-engineer at this stage. Use `write_to_file` or content replacement tools.
- **Execute Test**: Run the test suite again using the `run_command` tool.
- **Verify Success**: Confirm that the new test, along with all existing tests, passes successfully. If it still fails, iterate on the code until all turn green.

## Step 3: 🔵 Refactor Phase (Improve the code)
- **Review & Optimize**: Once tests are passing, review the codebase. Can the code be simplified? Are there duplicated logic segments? Can we implement better patterns or protections (like adding Database `UniqueConstraint`s)?
- **Refactor Safely**: Make the necessary structural or performance improvements.
- **Execute Test**: Run the test suite one final time.
- **Verify Integrity**: Because of the TDD approach, the tests act as an impenetrable safety net. If all tests still pass, the refactoring is successful!

## Step 4: Add Error Handling & Edge Cases
- When extending functionality (e.g., adding handling for timezone offsets or duplicate API returns), write a new test specifically simulating the edge case first (Back to Step 1). 
- Iterate through the loop to guarantee the edge case is officially protected.
