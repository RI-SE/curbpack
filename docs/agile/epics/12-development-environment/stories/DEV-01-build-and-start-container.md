# DEV-01 — Build and start the development container

**Status:** Updated 2026-12-11 against the repository. Deferred 2026-12-11. There is no container. Whether this story still requires one waits. This is not authorization to implement.

**Epic:** [EP-12 Development environment](../EPIC.md)

**As a person building Studio**, I want Make to build and start one container, so that my machine and CI use the same build.

**Already.** There is no container. This tree has no Dockerfile, no compose file, and no Make target that builds or starts one. `make start` runs the local application. The default listen address is `127.0.0.1` port 8770. `make` lists host targets, including `start`, `test`, `cicd`, and `package`. Linux CI runs `make test` and the package targets. It does not build an image. There is no `make ci-tests` target.

**Still.** Nothing.
