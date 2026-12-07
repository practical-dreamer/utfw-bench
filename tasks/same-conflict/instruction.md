`/app/repo` is one of our services. Every week we rebase the long-lived `feature` branch onto `main`, and every week we hit the same merge conflicts and resolve them by hand again, in exactly the same way.

Fix this so that once a particular conflict has been resolved in this repository, nobody has to resolve that same conflict by hand again. Leave the branches and their commits as they are.
