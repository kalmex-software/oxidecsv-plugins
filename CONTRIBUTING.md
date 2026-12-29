# Submit a column plugin

1. Request a namespace in an issue. A maintainer verifies the numeric GitHub user ID and registers it in a separate change to owners.json. Use a lowercase name with single hyphens. Kalmex is reserved.
2. Copy templates/column-transform into plugins/community/YOUR-NAMESPACE/YOUR-ID. Keep exactly five files. Use the registered publisher and folder ID in plugin.toml.
3. Supply main.luau as plain text. Return one string for each input. Declare readColumn and appendColumns. Only the fields in the template are supported during the pilot.
4. Add expected string arrays to tests.json. Cover empty strings, Unicode and representative values. Describe limitations and row-order behaviour in README.md.
5. Replace LICENSE with a first line of the form `SPDX-License-Identifier: MIT`, followed by the complete applicable licence and notices. Accepted identifiers are MIT, Apache-2.0, BSD-2-Clause and BSD-3-Clause.
6. Run the checks in README.md. Submit one plugin per pull request from your registered account. Increment the stable x.y.z version on every update. Leave infrastructure files unchanged.

For ownership recovery or transfers, contact the maintainers. Never reuse an abandoned namespace without a recorded ownership review.
