# Trace a published instruction

Use two independent starting points. Begin with the task as a reader would describe it. Then start at the code that implements the feature. The paths should meet in the materials available to that reader.

## Can a reader get there?

Consider a maintainer who needs to rotate local archives without deleting the originals. They may start at the archive command and have no idea that the option is called `--keep-source`. Follow the same route through the command list, subcommand help, linked pages and examples. Record the first decision they have to make without enough information. Check whether another spelling, a compatibility alias or a different documented procedure would get them there safely.

Find a comparable public option and its documentation. Establish which reference claims to cover all options and which pages give examples. If the project promises a complete list, cite that promise, the registration and the missing entry. A flag exposed only in an internal schema may be invisible to users. If ordinary help already answers the question, a selective tutorial may be sufficient. Check any explicit obligation to document the feature on a particular page.

Verify prerequisites, version limits, destructive effects, migration and recovery steps. Treat an obsolete command still presented as usable as a separate claim, even when another page gives correct instructions.

## Where was the wrong value introduced?

Suppose the installed archive guide says the source survives by default. Confirm the actual behavior for that build, including configuration overrides. Track the claim through the release process.

| Observation | Next check |
| --- | --- |
| The owning option definition itself claims the wrong default. | Identify the input that supplies the documentation and compare it with runtime selection. |
| The definition is right but a fresh render gives the wrong default. | Inspect the template and generator, including any hardcoded examples. |
| A fresh render is correct but the distributed checked-in page differs. | Confirm that the build consumes the checked-in page and identify the missed generation step. |
| The correct page exists in the build output but the user gets a different one. | Check package selection, installed paths and links, including help opened from the running plugin. |

Cite the responsible location and documented rebuild command. Correct the owning input, transformation or distribution step. Preserve generated files as reproducible outputs. Repeat the user's original route to verify the fix. An unused copy in the repository cannot establish a published error.

Keep comparisons within the same supported version. Generate files only with available local tools in a disposable copy. Skip uploads, publishing and remote calls. If you can inspect only a build tree, say what remains to be verified in the installed release.
