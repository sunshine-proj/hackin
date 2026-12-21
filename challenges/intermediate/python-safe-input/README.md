## Scenario

You have seen what happens to the help desk tool when somebody means harm. Now
you are the one who gets the call. The office wants to keep all three parts of
the tool, and it wants them back today.

## The application

The tool is running in the lab. Its files are in `~/app`, and a change works as
soon as you save it:

| File            | Purpose                                                |
| --------------- | ------------------------------------------------------ |
| `notes.py`      | Shows a file from the directory `notes`                |
| `greeting.py`   | Fills in a template                                    |
| `calculator.py` | Calculates quick sums                                  |
| `server.py`     | Receives the requests. It needs no change              |

In each file, the function `run` gets the visitor's text and returns the answer.
If it raises a `ValueError`, the visitor gets its message with status 400.

Try the tool with `ask`:

``` bash
ask notes welcome.txt
ask greeting 'Hello {user.name}, your ticket is {ticket}.'
ask calculator '(2 + 3) * 4'
```

And now as somebody who means harm:

``` bash
ask notes ....//private/backup.txt
ask greeting '{user.__class__}'
ask calculator 'open("/etc/hostname").read()'
```

## Editing files

Open a file with `nano`, for example `nano app/notes.py`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Repair the three files in any order, and select **Check my work** after each.
Everything that the office uses must keep working.

The previous author tried to list what is forbidden, and forgot something each
time. Describe what is allowed instead, and refuse the rest.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state. Errors of the
application are in `/tmp/server.log`.
