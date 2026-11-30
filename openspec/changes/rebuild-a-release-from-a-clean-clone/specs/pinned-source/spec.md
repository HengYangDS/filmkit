## MODIFIED Requirements

### Requirement: The supply's Git reads only the environment the supply gives it

The supply SHALL run Git reading none of the host's Git configuration, Git variables, per-user Git files, such as the ignore and attributes files that Git finds through `XDG_CONFIG_HOME`, or credential files, with no askpass program or prompt and over no transport but https, http and file, and SHALL refuse in one line a repository that asks for a credential, an address of another transport, and a Git that cannot be run or that runs past the supply's deadline.

#### Scenario: A repository that asks for a credential

- **WHEN** the repository answers 401; the host's Git configuration names a credential helper and a header for every address and for the repository's, and an askpass program; the environment carries a header of Git's configuration; and the home folder holds a credential file for the repository's host
- **THEN** the supply exits 1 with one line that names the repository and the commit, neither helper nor the askpass program runs, and no request carries a credential

#### Scenario: An address the host's configuration rewrites

- **WHEN** the host's Git configuration turns the repository's address into an SSH one
- **THEN** the supply fetches from the address the manifest names, and no SSH command runs

#### Scenario: An address of another transport

- **WHEN** the manifest names an SSH address
- **THEN** the supply exits 1 with one line that names the repository and the commit, and no SSH program runs

#### Scenario: A Git that cannot run or finish

- **WHEN** no Git can be run, or a Git command runs past the supply's deadline
- **THEN** the supply exits 1 with one line that names the repository, the commit and the cause

#### Scenario: The host's per-user Git files

- **WHEN** the host's environment names an `XDG_CONFIG_HOME`, below which Git would find its per-user ignore and attributes files, and a Git variable
- **THEN** no Git command of the supply is given either, and each runs with a home folder of the supply's own that holds no file of the host
