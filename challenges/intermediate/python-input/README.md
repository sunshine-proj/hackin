## Scenario

A help desk uses a small internal web tool written in Python. After a security
review, its author added filters for "dangerous" input. The tool still does
exactly what it is told, only a little less directly.

The tool has three parts:

1.  A **notes reader** that opens text files by name.
2.  A **greeting preview** that fills in a template.
3.  A **calculator** for quick sums.

## Your task

Each part has one flaw and hides one flag. You can do them in any order. For
each one, work out what the author expected as input, what the code does with
it, and what else that allows.

You do not have the source code. Error messages will tell you a lot.

## Think about the fix

For each flaw, ask how you would repair it without a list of forbidden words:

-   Which names should the notes reader accept?
-   Does the greeting need a template language at all?
-   What is the smallest language a calculator needs?

## Scope

Attack only the lab's own address. If you manage to run code, it runs inside
the lab, and it has everything you need.

## If something breaks

Reset the lab.
