# Secure repositories

A trust boundary is a place where data or authority crosses in or out.

Secret placement and untrusted text are in `SKILL.md`, under "Secure repositories". Do not restate those rules here.

The boundaries are:

- Authentication or authorization
- Input from a user, a file, or another system
- Markup sent to a browser
- A query built for a data store
- A subprocess, a shell, or eval
- An outbound request, a redirect, or a webhook
- Deserialization of data you did not produce
- File mode, ownership, or a service account
- A dependency, a lockfile, or a build script
- A job that runs code you did not write
- Cryptography, a session cookie, or a token

## When you create a repository

Add a gitignore for secrets, local environment files, dependencies, and build output before the first commit.

Add an example environment file only when the project needs one. Fill it with empty placeholders.

Commit the lockfile when the ecosystem has one.

Do not add a scanner, a policy file, or a workflow the user did not ask for.

## When you find a secret in history

Stop. Name the path. Do not print a token prefix. Say that deleting the latest copy is not enough. Say that the user must rotate the secret.

## At a trust boundary

Deny by default. A missing credential is a refusal.

Authorize on the server. A hidden field, a client role, or a source address is not authority.

Reject input with the wrong type, the wrong length, or a value outside the allowed set.

Use a parameterized query. Do not join untrusted text into a query.

Pass an argument list to a process. Do not pass untrusted text through a shell.

Make sure that a resolved path stays inside the allowed root.

Encode output for its context. Do not insert untrusted markup.

When the user supplies an address, allow destinations by list. Do not follow an open redirect.

Do not log a secret, a session token, or a full payment number.

Read the package name before you add it. Make sure that it is the package you meant. Pin it with the project lockfile. Add it only when you can name why it is needed.

Do not turn off TLS verification, authentication, or a sandbox to force a pass.

A job that runs untrusted code must not receive a secret.

Do not pipe a remote script into a shell.

A secret file must not be world-readable. Do not set mode 777. Do not run as root when the project already has a service user.

If the project requires signed commits, do not make an unsigned commit.

Pin a third-party action to a commit the project already trusts. If the project has no such pin, ask before you add the action.

## During grill

A plan that crosses a trust boundary adds that choice to the frontier. Read the control that exists in the project. The recommended answer must follow this file.

## Evidence

During the four steps, run the project check that covers the boundary. If dependencies changed and the project has an audit command, run that command too.

Name the boundary in the reply. A claim that the change is secure needs the evidence from step 4.
