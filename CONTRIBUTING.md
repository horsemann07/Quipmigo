# Contributing to Quipmigo

Thank you for your interest in contributing to Quipmigo! We welcome bug fixes, new features, performance improvements, documentation updates, and creative ideas that make Quipmigo a better desktop companion.

## 1. Contribution Guidelines

| 🟢 Encouraged | 🔴 Not Allowed |
|---|---|
| ✅ Bug fixes | ❌ Malicious code |
| ✅ New features | ❌ Hidden tracking or telemetry |
| ✅ Performance improvements | ❌ Unauthorized commercial usage |
| ✅ UI/UX improvements | ❌ Removing copyright notices |
| ✅ New animations and dialogues | ❌ Copyright-infringing assets |
| ✅ Documentation improvements | ❌ Committing credentials or secrets |
| ✅ Security improvements | ❌ Hiding source code modifications |
| ✅ Automated testing | ❌ Breaking existing functionality |

## 2. Getting Started

### Prerequisites

- Windows operating system
- Git
- Required development tools and dependencies specified in README.md
- Visual Studio Code or another suitable development environment

### Clone the Repository

Fork the official repository and clone your fork:

```bash
git clone https://github.com/YOUR_USERNAME/Quipmigo.git
cd Quipmigo
```

Add the official repository as upstream:

```bash
git remote add upstream https://github.com/horsemann07/Quipmigo.git
```

Synchronize with the latest development branch:

```bash
git fetch upstream
git switch master
git merge upstream/master
```

## 3. Branching Strategy

The `master` branch is the primary stable branch.

All contributions should be developed in separate branches.

| Branch | Purpose |
|---|---|
| `master` | Stable source code |
| `feature/<name>` | New functionality |
| `bugfix/<name>` | Bug fixes |
| `hotfix/<name>` | Critical fixes |
| `docs/<name>` | Documentation changes |
| `refactor/<name>` | Code restructuring |
| `test/<name>` | Testing improvements |
| `security/<name>` | Security improvements |
| `release/<version>` | Release preparation |

Example:

```bash
git switch -c feature/new-reminder
```

Do not submit unrelated changes within the same pull request.

## 4. Coding Standards

- Write clean, readable, modular, and maintainable code.
- Follow the existing project architecture and naming conventions.
- Avoid unnecessary dependencies and code duplication.
- Use meaningful variable, function, and class names.
- Document complex logic and public interfaces.
- Implement appropriate error handling.
- Avoid hardcoded credentials, paths, and configuration values.
- Maintain backward compatibility wherever possible.
- Remove unused code and unnecessary debug logs.

## 5. UI and Character Contributions

Contributions involving characters, animations, dialogues, and visual assets should:

- Maintain a consistent Quipmigo visual identity.
- Provide smooth and responsive animations.
- Minimize CPU, GPU, and memory consumption.
- Avoid repetitive or disruptive behavior.
- Respect user preferences and notification settings.
- Use original or appropriately licensed assets.
- Avoid offensive, discriminatory, or inappropriate content.

Do not submit copyrighted characters, models, music, or other assets without appropriate permission or licensing.

## 6. Commit Message Guidelines

Quipmigo follows the Conventional Commits format:

```text
<type>: <short description>
```

| Type | Purpose |
|---|---|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation |
| `style` | Formatting changes |
| `refactor` | Code restructuring |
| `perf` | Performance improvement |
| `test` | Test additions or updates |
| `build` | Build system changes |
| `ci` | CI/CD changes |
| `security` | Security improvements |
| `chore` | Maintenance tasks |
| `license` | License changes |

Examples:

```text
feat: add configurable water reminders
fix: resolve duplicate morning notifications
docs: update installation guide
perf: reduce background CPU utilization
ci: automate Windows installer generation
security: improve local configuration validation
```

## 7. Testing Requirements

Before submitting a pull request, verify all affected functionality.

- [ ] Application builds successfully.
- [ ] Application launches without errors.
- [ ] Existing features continue to work.
- [ ] New functionality is tested.
- [ ] No unexpected crashes or exceptions.
- [ ] System tray functionality works.
- [ ] Reminder functionality works correctly.
- [ ] Task data and user settings are preserved.
- [ ] CPU and memory usage remain acceptable.
- [ ] Installation and upgrade functionality are tested where applicable.
- [ ] Documentation is updated where necessary.
- [ ] Relevant CI/CD checks pass.

Include screenshots, logs, or test results when applicable.

## 8. Security and Privacy

Quipmigo prioritizes user security and privacy.

Contributors must not introduce:

- Unauthorized data collection.
- Hidden network communication.
- Malicious scripts or executables.
- Hardcoded passwords, tokens, or API keys.
- Unnecessary administrator privileges.
- Unauthorized access to personal files.
- Insecure storage of sensitive information.
- Unverified or malicious dependencies.

Security vulnerabilities should be reported privately to the project maintainer rather than disclosed publicly before a fix is available.

## 9. Submitting Changes

Stage and commit your changes:

```bash
git add .
git commit -m "feat: add new functionality"
```

Push your feature branch:

```bash
git push -u origin feature/new-reminder
```

Create a pull request targeting the `master` branch of the official Quipmigo repository.

### Pull Request Checklist

- [ ] Clear title and description.
- [ ] Purpose of the change explained.
- [ ] Related issue linked, if available.
- [ ] Testing completed.
- [ ] Screenshots attached for visual changes.
- [ ] Documentation updated.
- [ ] No unrelated changes included.
- [ ] No credentials or sensitive information included.
- [ ] License requirements followed.

All pull requests are subject to maintainer review. Submission does not guarantee acceptance.

## 10. Reporting Bugs

When reporting a bug, include:

- Quipmigo version.
- Windows version.
- Description of the problem.
- Steps to reproduce.
- Expected behavior.
- Actual behavior.
- Screenshots or relevant logs.

Remove sensitive information before sharing logs.

## 11. Requesting New Features

Feature requests should explain:

- The proposed functionality.
- The problem it solves.
- Expected user benefits.
- Suggested implementation, if available.
- Potential impact on performance or security.

Discuss major architectural changes with the maintainer before starting implementation.

## 12. Release and Versioning

Quipmigo follows Semantic Versioning:

```text
MAJOR.MINOR.PATCH
```

| Version | Purpose |
|---|---|
| `v2.0.0` | Major release |
| `v2.1.0` | New functionality |
| `v2.1.1` | Bug fixes |

Official releases and version tags are managed by the project maintainer.

Official Windows releases should include:

- Windows installer executable.
- Release notes.
- Version information.
- Relevant installation instructions.
- License information.

Contributors must not represent unofficial builds as official Quipmigo releases.

## 13. Licensing and Contribution Ownership

Project-owned Quipmigo code and documentation are licensed under the MIT License. See [LICENSE](LICENSE) and [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

By submitting a contribution, you confirm that:

- You have the necessary rights to submit the contribution.
- Your contribution does not infringe third-party intellectual property rights.
- You agree to make your contribution available under the project's license.
- You understand that MIT allows commercial use of covered software, subject to its notice requirements. Separate third-party rights still apply.
- You retain copyright ownership of your original contributions while granting the project the rights provided under the applicable license.

Refer to [LICENSE](LICENSE) for the complete license terms.

## 14. Community Conduct

All contributors are expected to:

- Be respectful and professional.
- Provide constructive feedback.
- Respect different ideas and perspectives.
- Avoid harassment and personal attacks.
- Collaborate toward improving the project.

## 15. Project Maintainer

**Project:** Quipmigo

**Maintainer:** Raghav Jha

**Official Repository:** https://github.com/horsemann07/Quipmigo

**License:** MIT (project-owned code and documentation)

---

Thank you for helping make Quipmigo better!

**Built with creativity. Improved through collaboration.**