# Changelog

## [2.1.0](https://github.com/Azure/osdu-spi/compare/v2.0.0...v2.1.0) (2026-12-31)


### ✨ Features

* **docs:** Add a Tests tab built from fork test readings ([#319](https://github.com/Azure/osdu-spi/issues/319)) ([c84bd4c](https://github.com/Azure/osdu-spi/commit/c84bd4c4c1fa80b663151408f8a026281a6565f5))
* **resolver:** Add role:&lt;ROLE&gt; binding sources ([#311](https://github.com/Azure/osdu-spi/issues/311)) ([6c968fc](https://github.com/Azure/osdu-spi/commit/6c968fc84dcff1ec88338ed51e340e2e71b7b805))


### 🐛 Bug Fixes

* **acceptance:** Ask Maven Central first in the prewarm ([#315](https://github.com/Azure/osdu-spi/issues/315)) ([831a536](https://github.com/Azure/osdu-spi/commit/831a536cfae6cf9599a40386579ded2c6545689f))
* **build:** Let Maven use the cached ~/.m2 repository ([#317](https://github.com/Azure/osdu-spi/issues/317)) ([77e1a05](https://github.com/Azure/osdu-spi/commit/77e1a059ac7e9e433bc0d97409e54cfb040c0c65))
* **build:** Read the community registry with an empty job token ([#318](https://github.com/Azure/osdu-spi/issues/318)) ([7a3166a](https://github.com/Azure/osdu-spi/commit/7a3166a0ec00e47c0a8b56f6914e791e6163fb8d))
* **cascade:** Match release PRs by branch prefix and skip duplicate release PRs ([#313](https://github.com/Azure/osdu-spi/issues/313)) ([1abbfc6](https://github.com/Azure/osdu-spi/commit/1abbfc6a9ed6564c341f8eadcdc90418defea51a))


### 📚 Documentation

* **adr:** Define milestone major versions in ADR-046 ([18d6b2e](https://github.com/Azure/osdu-spi/commit/18d6b2e3d8badfd17fbb03f9409acbefbdc99b09))
* **adr:** Improve ADR readability and prose structure ([#314](https://github.com/Azure/osdu-spi/issues/314)) ([dd100f6](https://github.com/Azure/osdu-spi/commit/dd100f64db467752a61c65f06ba40868f9638ca3))
* **adr:** Take a shared major version at each milestone ([95cb082](https://github.com/Azure/osdu-spi/commit/95cb08264cf731af1c04d1b486a03be84efdc658))
* **release:** Add 2.0.0 release notes ([17632de](https://github.com/Azure/osdu-spi/commit/17632dec5f4051b8485846181d365f67e508c123))
* **release:** Add 2.0.0 release notes and index page ([b43a2c6](https://github.com/Azure/osdu-spi/commit/b43a2c608994dc2386da9868cf4c65b0e24315dc))
* **release:** Clarify per-service versioning between milestones ([4067f99](https://github.com/Azure/osdu-spi/commit/4067f99d41dd2a0dcde2db6877f8fd1b891113b4))
* **tests:** Add partition's test reading ([#320](https://github.com/Azure/osdu-spi/issues/320)) ([b724cc7](https://github.com/Azure/osdu-spi/commit/b724cc7cbc6c479a598bfa6e6a89df8c12607447))
* **tests:** Lead the test pages with what could stop ([#321](https://github.com/Azure/osdu-spi/issues/321)) ([ab8ed25](https://github.com/Azure/osdu-spi/commit/ab8ed254bbe52b68d1975f9e76987a20901fa807))

## [2.0.0](https://github.com/Azure/osdu-spi/compare/v1.5.0...v2.0.0) (2026-12-01)


### 🐛 Bug Fixes

* **template:** Cancel superseded validate runs per pull request ([732d061](https://github.com/Azure/osdu-spi/commit/732d061fbf19ccae5d7d034b39c866a96dc4138a))
* **template:** Cancel superseded validate runs per pull request ([6c096a1](https://github.com/Azure/osdu-spi/commit/6c096a1e01c80d3d3211cfe50b16758922555312))
* **template:** Exempt only the shipped legal files, not every NOTICE-* name ([8b6dc0f](https://github.com/Azure/osdu-spi/commit/8b6dc0f4cff145f6f7cb607d41aa7e0ce8beefc7))
* **template:** Exempt only the shipped legal files, not every NOTICE-* name ([2b107a9](https://github.com/Azure/osdu-spi/commit/2b107a99c96f3fce5ca620d14638d9bb286c28eb))
* **template:** Gate loader writes on authorized schema reads ([89eddb4](https://github.com/Azure/osdu-spi/commit/89eddb472ad9f60aa8ef0d8c1b71ea7ed585d70c))
* **template:** Recover cascade from merge conflicts on retry ([9f28e07](https://github.com/Azure/osdu-spi/commit/9f28e07e735c66061bbfb71b1e916320b32f2ec2))
* **template:** Recover the cascade from merge conflicts on retry ([2430aa0](https://github.com/Azure/osdu-spi/commit/2430aa018326533a7477b8b55890cb9da4fd1e0c))
* **template:** Require authorized reads before the schema loader writes ([58ac171](https://github.com/Azure/osdu-spi/commit/58ac1714443ea67d2bf9023eaafd20cd4ef9a046))
* **template:** Run Dependabot Validation on requirements.txt bumps ([db4159d](https://github.com/Azure/osdu-spi/commit/db4159d463fbb4a61f0c4311a40f0c91673c557c))
* **template:** Skip duplicate cascade failure issue on conflict ([d37f5c1](https://github.com/Azure/osdu-spi/commit/d37f5c158f12a3dd496bd38fd1b387355d8b0ad3))
* **template:** Validate dependabot bumps to .txt files ([483fd88](https://github.com/Azure/osdu-spi/commit/483fd889c31ec05655366c92ff9351549d719e97))


### 📚 Documentation

* **adr:** Amend ADR-046 for one-time version alignment ([7839b19](https://github.com/Azure/osdu-spi/commit/7839b19f7485fdc4835d2a3bbc0f651a1bf599e9))
* **adr:** Amend ADR-046 for one-time version alignment ([3da1a45](https://github.com/Azure/osdu-spi/commit/3da1a4551c439636efd6e8dcd8ec8690c0d0d091))

## [1.5.0](https://github.com/Azure/osdu-spi/compare/v1.4.0...v1.5.0) (2026-11-23)


### ✨ Features

* **acceptance:** Add forward:&lt;target&gt;:host/port bindings ([fbf20e8](https://github.com/Azure/osdu-spi/commit/fbf20e84341aa19408d9b10eacdc1f96d0963f97))
* **acceptance:** Add suite forwards and Key Vault secret fetch ([05f37c1](https://github.com/Azure/osdu-spi/commit/05f37c13f9d85e6724ce5d7daeadb99f64497b62))
* **acceptance:** Fetch suite secrets and port-forward to in-cluster services ([18b6884](https://github.com/Azure/osdu-spi/commit/18b6884efad210b1568d735be51b1418e8bfe2d5))
* **acceptance:** Forward:&lt;target&gt;:host and :port bindings ([1041364](https://github.com/Azure/osdu-spi/commit/104136490270fef0d6fac1bbf22548248bac56fe))
* **acceptance:** Pytest acceptance suites ([cdf1bbb](https://github.com/Azure/osdu-spi/commit/cdf1bbb91e62221dede74cc9c73345f1c8156769))
* **acceptance:** Support pytest suites in the descriptor ([d93c32c](https://github.com/Azure/osdu-spi/commit/d93c32c0db5dc82f48477de5f1eb827e58c98879))
* **acceptance:** Trust forwarded CA in suite JVM trust store ([058fb84](https://github.com/Azure/osdu-spi/commit/058fb845b4b9bc55ba8bed9ce76d8a2c4e74bcdc))
* **acceptance:** Trust forwarded CA in suite JVM trust store ([294af61](https://github.com/Azure/osdu-spi/commit/294af6136b985fce39074bcac6bc4710f4359703))
* **build:** Copy license notices into published images ([8ae1596](https://github.com/Azure/osdu-spi/commit/8ae159668f50520227cf6e4e10841d8917a1ec1f))
* **build:** Copy license notices into published images ([f73ecc8](https://github.com/Azure/osdu-spi/commit/f73ecc8ef38da9a0fa1b007b591487bc116a3c3a))
* **fleet:** Add fleet release workflow and bom.json builder ([5436222](https://github.com/Azure/osdu-spi/commit/5436222e6060f8914ac9e9de118e58b80a35e0f3))
* **fleet:** Add spi-fleet skill to pace fleet rollouts ([beeacb6](https://github.com/Azure/osdu-spi/commit/beeacb6228a4b114b34e37c12150fb02b141d205))
* **fleet:** Add the fleet release workflow and bom.json ([614b9c6](https://github.com/Azure/osdu-spi/commit/614b9c6c19e717be786441f7c14e163a541beb98))
* **fleet:** Add the spi-fleet skill to pace fleet rollouts ([f7fb6f4](https://github.com/Azure/osdu-spi/commit/f7fb6f43686ed5dfa397b2196c933be883cb2f5f))
* **fleet:** Judge sync PRs by their Sync Build status ([4488b60](https://github.com/Azure/osdu-spi/commit/4488b60f7909bbd9dc45f001b83b543a9a824b21))
* **governance:** Open the NOTICE pull request from the weekly run ([ab7721f](https://github.com/Azure/osdu-spi/commit/ab7721f0aa4a8c510160e822678e4be65259ed88))
* **governance:** Register forks with Component Governance and generate NOTICE ([7d269b5](https://github.com/Azure/osdu-spi/commit/7d269b57e9b114711a7de9d0052b5ae4fd261e97))
* **governance:** Register forks with Component Governance and generate NOTICE ([8f0d1cd](https://github.com/Azure/osdu-spi/commit/8f0d1cdd3003f82c8803261413e78bc8b2d1e53f))
* **notice:** Plant NOTICE-OSDU-SPI in forks from source headers ([242f2f3](https://github.com/Azure/osdu-spi/commit/242f2f35f15dd505fc0091aa76ca8b71d0979993))
* **notice:** Plant NOTICE-OSDU-SPI in forks from source headers ([1d5393f](https://github.com/Azure/osdu-spi/commit/1d5393fe96fb59e5ab52ac04edfeb684de79bdea))
* **resolver:** Accept a componentGovernance descriptor section ([2a9b74e](https://github.com/Azure/osdu-spi/commit/2a9b74e85ded6cff2535f0f6ebafb3e4e2a76aee))
* **settings:** Reconcile merge-commit auto-merge settings ([2c308e3](https://github.com/Azure/osdu-spi/commit/2c308e33d3175f1eaa2ac193e421e8137df6a6c3))


### 🐛 Bug Fixes

* **acceptance:** Accept dotted pod names and tolerate missing secrets ([b03addf](https://github.com/Azure/osdu-spi/commit/b03addfdbac383365969ccddbf12621aa59ffe54))
* **acceptance:** Build each shared pytest venv once and dry-run Cucumber in the prewarm ([4a202e1](https://github.com/Azure/osdu-spi/commit/4a202e13b74722b52d059e7ef35672ce178f8f0f))
* **acceptance:** Dry-run Cucumber in the provider prewarm ([b237cc9](https://github.com/Azure/osdu-spi/commit/b237cc9a39aa2fe2414a02899c3fa1d9ea80a9a2))
* **acceptance:** Emit each shared pytest suite path once ([466cea2](https://github.com/Azure/osdu-spi/commit/466cea2245be8e71e83d1fc166c8515ad30c55d1))
* **acceptance:** Harden forwarded CA detection in truststore ([2e03e02](https://github.com/Azure/osdu-spi/commit/2e03e02e6c7702153784e34ecf817c2aa8421b02))
* **acceptance:** Harden truststore script and secret fetch ([36d0310](https://github.com/Azure/osdu-spi/commit/36d0310726a9c1786cd4f6b892a940b5e3e85fed))
* **acceptance:** Keep caller id for rootless podman truststore ([aac8d02](https://github.com/Azure/osdu-spi/commit/aac8d0226e9bd538e61e09e6b5ab9022fb029c20))
* **acceptance:** Keep secret values intact, accept dotted pod names, tighten forward readiness ([b452526](https://github.com/Azure/osdu-spi/commit/b4525267efd7f97753c87f57ab6c06835827a884))
* **acceptance:** Name pytest venvs with + and reject shared paths ([5234b6d](https://github.com/Azure/osdu-spi/commit/5234b6d0a2a1649c4e870b5516c079f84a48195b))
* **acceptance:** Prewarm providers with a -Dtest method filter ([8da8576](https://github.com/Azure/osdu-spi/commit/8da8576c4641f1108647d66b1d94f4252e324b33))
* **acceptance:** Prewarm providers with a -Dtest method filter ([5bd1c03](https://github.com/Azure/osdu-spi/commit/5bd1c032c1a5c956704ac0c8fb39e97cd284d971))
* **acceptance:** Prewarm surefire and failsafe test providers ([b7ed379](https://github.com/Azure/osdu-spi/commit/b7ed379cee15e4c3aa0ffaa36283a006d7d72eb5))
* **acceptance:** Prewarm surefire providers in the acceptance image ([d430769](https://github.com/Azure/osdu-spi/commit/d4307694b18b20f345d78cfbc04f80fb2097b375))
* **acceptance:** Put pytest venv first on PATH in entrypoint ([7236c5c](https://github.com/Azure/osdu-spi/commit/7236c5cea757f580532a49b958f68d09bf209f17))
* **acceptance:** Put the pytest suite's venv on PATH ([1aaa0c3](https://github.com/Azure/osdu-spi/commit/1aaa0c33ff4dfdf17628a2d645976662e4d8ae43))
* **acceptance:** Read forward pid before port readiness check ([8de3222](https://github.com/Azure/osdu-spi/commit/8de3222a57d7b9c81a7933a97b5ead8064527447))
* **cg:** Keep the image gate in step with validate.yml push paths-ignore ([30db554](https://github.com/Azure/osdu-spi/commit/30db554f0efca99d2ffa49c04b0be6d1aae26978))
* **ci:** Build config-only pushes without borrowing the environment ([860b52c](https://github.com/Azure/osdu-spi/commit/860b52c595383b63cca5b179b2f989d7272057fd))
* **ci:** Count dropped template files as sync updates ([06a8243](https://github.com/Azure/osdu-spi/commit/06a8243fcacf809d6d0cef6b3171ca9c40ca8b5c))
* **ci:** Count dropped template files as sync updates ([40dd935](https://github.com/Azure/osdu-spi/commit/40dd9358ef6f220f353fdf76f6ba8db9d08d2cc1))
* **ci:** Replace slashes in branch name for Maven revision ([f9d3b21](https://github.com/Azure/osdu-spi/commit/f9d3b21a0b14da11487b9fa91c451b1110b48b3e))
* **ci:** Replace slashes in branch name for Maven revision ([a0ebd35](https://github.com/Azure/osdu-spi/commit/a0ebd35786dad4a60b5e29062fdd3196a8a67490))
* **ci:** Retag release images from the release tag's commit ([a37fdda](https://github.com/Azure/osdu-spi/commit/a37fddac423b9fe60f7b6d74224871c21385f5b9))
* **ci:** Sanitize branch name used as Maven revision ([8935867](https://github.com/Azure/osdu-spi/commit/8935867cc2129dc6cbc7415374fc712b917b2063))
* **ci:** Sanitize branch name used as Maven revision ([ae931af](https://github.com/Azure/osdu-spi/commit/ae931af055e183302dcccf3ca7b8b8f280b7d84e))
* **ci:** Skip the borrow on config-only pushes and retag the release commit ([30e9fe0](https://github.com/Azure/osdu-spi/commit/30e9fe01d928c148e3017409a059cca59cec0914))
* **ci:** Stop retag treating registry errors as missing tags ([86c4f4d](https://github.com/Azure/osdu-spi/commit/86c4f4db34ff59386228d69bdc8b40c1d8da5095))
* **fleet:** Read image name from SERVICE_NAME repo variable ([5398e93](https://github.com/Azure/osdu-spi/commit/5398e9339b7236baecdf7e8b82366041c137c0f7))
* **fleet:** Read image name from SERVICE_NAME repo variable ([dc6cd99](https://github.com/Azure/osdu-spi/commit/dc6cd99c8ece4464b0d4dae626c8cbc54966cd2a))
* **fleet:** Size merge groups to free Validation lanes ([c035546](https://github.com/Azure/osdu-spi/commit/c0355467da49fc16029c003cd6ab5a1bd459568a))
* **governance:** Address review of the image gate, image name and cutover ([1714684](https://github.com/Azure/osdu-spi/commit/17146847a72a22d9589707240ac2954147a15f0d))
* **governance:** Date the push by its check suites and list image packages ([cfa1fbf](https://github.com/Azure/osdu-spi/commit/cfa1fbf78a74c1d0736b931d029690266f5929f2))
* Mount host CA certificates read-only in the Sync Build sandbox ([1a4730d](https://github.com/Azure/osdu-spi/commit/1a4730d327268b5c2a57257fb7289738d4357b0a))
* Mount host CA certificates read-only in the Sync Build sandbox ([779155f](https://github.com/Azure/osdu-spi/commit/779155fb865b506c132f90e0f1ae413f3f33cac8))
* **notice:** Map azure copyright holder to Microsoft Corporation ([f9f4a47](https://github.com/Azure/osdu-spi/commit/f9f4a472bb11c765f94c6b9700d9df5a540d9471))
* **notice:** Skip .github when collecting copyright holders ([bcd5c0a](https://github.com/Azure/osdu-spi/commit/bcd5c0a159a0125b9ecb0227af11aac87b265d57))
* **sync:** Drop statuses write from the sync build job ([ff6ed0b](https://github.com/Azure/osdu-spi/commit/ff6ed0b60a7210a0eaecbd07d83bc430f6a25f8b))
* **sync:** Drop statuses write from the sync build job ([34948f5](https://github.com/Azure/osdu-spi/commit/34948f5f8e093e0bfe27505d7fb4da16c1706de7))
* **sync:** Run the sync build's Maven in a docker sandbox ([d3ddff5](https://github.com/Azure/osdu-spi/commit/d3ddff562b24cf3b259c8a215fd8b7962df1eb97))
* **template:** Build when a legal notice is deleted or code is renamed onto a config path ([297248f](https://github.com/Azure/osdu-spi/commit/297248f0ab87c05d0502dfd21fe981e1c92649ea))
* **template:** Limit legal-notice skip to root files and rebuild on LICENSE merge ([bb3058a](https://github.com/Azure/osdu-spi/commit/bb3058a46c82f39c7f92b020084767b3f8499640))
* **template:** Skip PR build and CodeQL for legal-notice-only changes ([d4748dc](https://github.com/Azure/osdu-spi/commit/d4748dc756577a0b14c58983a517ddea54cd8868))
* **template:** Skip PR build and CodeQL for legal-notice-only changes ([cbb2311](https://github.com/Azure/osdu-spi/commit/cbb23118340320cc260b5f1a87082087312d7a8e))
* **workflows:** Mask multiline secrets and clean up secrets file ([fcdd017](https://github.com/Azure/osdu-spi/commit/fcdd017c35381b047fd8f758e91c15a52a5f6a62))
* **workflows:** Remove pull_request_target triggers ([df480b6](https://github.com/Azure/osdu-spi/commit/df480b643259ee20f99ccc4851b92431d7b0346e))
* **workflows:** Use exact-match upstream tag for correlation ([185b57b](https://github.com/Azure/osdu-spi/commit/185b57bfa097841bc0852528fd0879d740741e7c))
* **workflows:** Use exact-match upstream tag for correlation ([b6d2714](https://github.com/Azure/osdu-spi/commit/b6d2714abf9870b27f1ef3f8fdb9d850a5a9e040))


### 📚 Documentation

* **adr:** Add ADR-046 for fleet release and BOM ([24d5347](https://github.com/Azure/osdu-spi/commit/24d5347c9f11da453313c4fab7b7ffb0d5e2a127))
* **adr:** Add overview diagram to pytest suites ADR ([49d534c](https://github.com/Azure/osdu-spi/commit/49d534cf2af64d2b3fb2182f91a9fb7143a005c3))
* **fleet:** Add -R repo flag to gh run rerun commands ([e12e396](https://github.com/Azure/osdu-spi/commit/e12e39665875a919f68778c9f02a5ba87362ef37))
* **governance:** Record ADR-046 and the Component Governance runbook ([fbbb818](https://github.com/Azure/osdu-spi/commit/fbbb8180e28ac09b290c06f4ff59136a43a48315))


### 🔧 Miscellaneous

* **deps:** Bump certifi from 2025.10.5 to 2026.10.19 in /doc ([bab3ee2](https://github.com/Azure/osdu-spi/commit/bab3ee246cc0470e1a05cbe3fa7c8c767228b3d3))
* **deps:** Bump certifi from 2025.10.5 to 2026.10.19 in /doc ([6d0508b](https://github.com/Azure/osdu-spi/commit/6d0508b984934cbbcfeb226440db2db781a169f1))
* **deps:** Bump openjdk/jdk from `1f04a62` to `292f024` in /build in the docker group ([b828150](https://github.com/Azure/osdu-spi/commit/b8281504743af81f781ade67744f706b9f146cf0))
* **deps:** Bump openjdk/jdk from `292f024` to `9768f7d` in /build in the docker group ([f5a483b](https://github.com/Azure/osdu-spi/commit/f5a483b7f2e670b5293db2e7b4657f7de6071d59))
* **deps:** Bump openjdk/jdk in /build in the docker group ([f49e1a0](https://github.com/Azure/osdu-spi/commit/f49e1a01b6ca9004cb503a7eee76c29ef28a6431))
* **deps:** Bump openjdk/jdk in /build in the docker group ([13b9664](https://github.com/Azure/osdu-spi/commit/13b9664fccc9dc91195da7a969cad00d18a40036))
* **deps:** Bump the docker group across 1 directory with 2 updates ([632f390](https://github.com/Azure/osdu-spi/commit/632f390b325ebe4b4c9ec764fdabaa7656e7ea69))
* **deps:** Bump the docker group across 1 directory with 2 updates ([a5100a9](https://github.com/Azure/osdu-spi/commit/a5100a9012b41e386754969e3dab5d44e996cfa7))
* **deps:** Bump the docker group across 1 directory with 3 updates ([c87f563](https://github.com/Azure/osdu-spi/commit/c87f563019cb5f64495af178acfde4c3e7768ea3))
* **deps:** Bump the docker group across 1 directory with 3 updates ([5a4e7e1](https://github.com/Azure/osdu-spi/commit/5a4e7e1d2e401a860dbc13bd01be85956cbcd119))
* **deps:** Bump the docker group in /build with 2 updates ([792f5ab](https://github.com/Azure/osdu-spi/commit/792f5ab30beb28896ee4683dbfdebf146b408a1e))
* **deps:** Bump the docker group in /build with 2 updates ([feae8ad](https://github.com/Azure/osdu-spi/commit/feae8ad60b59a5d1f206631bbb7b98baefb6d91f))


### ♻️ Code Refactoring

* **workflows:** Remove pull_request_target triggers ([03c69f3](https://github.com/Azure/osdu-spi/commit/03c69f3a1fd516caeffb140318ff1f29c5bba05a))


### 🧪 Tests

* **build:** Assert agent stage pins runtime-17 base image ([44fc6cf](https://github.com/Azure/osdu-spi/commit/44fc6cf519bc281c4c0af639960e1797a5f3049b))


### ⚙️ Continuous Integration

* **release:** Fetch retag helper from checkout instead of second clone ([0c6c5e5](https://github.com/Azure/osdu-spi/commit/0c6c5e5f4e18e5bb4acce1e90c6b28a6c70c1500))
* **sync:** Exec docker run in sandbox build script ([934035a](https://github.com/Azure/osdu-spi/commit/934035afd1e547afb3465daad92ee44859dd2779))
* **sync:** Rename sync_sha job output to sync_tip ([ec964bd](https://github.com/Azure/osdu-spi/commit/ec964bdd9d9106111dfbc3740b3b0baaf46e8827))
* **sync:** Run mvn -v from / in setup-maven action ([77d8874](https://github.com/Azure/osdu-spi/commit/77d8874e1e27695b23a15aff1f62cff511fc88c6))
* **sync:** Run sync build Maven in a docker sandbox ([4e88c49](https://github.com/Azure/osdu-spi/commit/4e88c49a8c0814576d5a8b02cad22ff74023ca60))
* **validate:** Title environment timeout error annotations ([260f30b](https://github.com/Azure/osdu-spi/commit/260f30b45b4369074d9a0fef6457456d7d2991fc))

## [1.4.0](https://github.com/Azure/osdu-spi/compare/v1.3.0...v1.4.0) (2026-10-14)


### ✨ Features

* **ci:** Deploy-only lane, with build env and stamping follow-ups to [#258](https://github.com/Azure/osdu-spi/issues/258) ([0461fcd](https://github.com/Azure/osdu-spi/commit/0461fcdf967892b060b1b7448eeeb461512ae8da))
* **ci:** Fork_owned paths for planted resources and a per-fork BUILD_ENV ([592f6e6](https://github.com/Azure/osdu-spi/commit/592f6e623af67866f62606bda704b6277f46ce3e))
* **ci:** Render fork resources from fork_owned and export BUILD_ENV ([5038c51](https://github.com/Azure/osdu-spi/commit/5038c51a522d7fa016054b9849f51fb1745b8c0e))
* **ci:** Support deploy-only descriptors with empty tests map ([f2fdd21](https://github.com/Azure/osdu-spi/commit/f2fdd2120092d11cb5335ee3f4b7c021a6efa3ea))
* **ci:** Sync template when dependabot dirs drift from fork trees ([7a1e2d2](https://github.com/Azure/osdu-spi/commit/7a1e2d23e36eaff0c72565fd13d07fde849db6e7))


### 🐛 Bug Fixes

* **ci:** Escape rejected names in fork_resources logs ([8b34036](https://github.com/Azure/osdu-spi/commit/8b34036e355b3c98938a0df701df288951ced04e))
* **ci:** Keep $GITHUB_WORKSPACE_X literal in build-env ([0582bde](https://github.com/Azure/osdu-spi/commit/0582bde24c6485a6f780b134dbfec53e3c99f75e))
* **ci:** Reject unrenderable fork_owned paths ([0ff60b4](https://github.com/Azure/osdu-spi/commit/0ff60b4faa714d79e6c7c2434a311e9d689571f8))
* **ci:** Reserve M2_HOME and MAVEN_HOME in BUILD_ENV ([d1fb13a](https://github.com/Azure/osdu-spi/commit/d1fb13a69d38debd1b890c49765b3f7590b0981a))
* **ci:** Skip test-caller steps on deploy-only runs ([f018725](https://github.com/Azure/osdu-spi/commit/f0187253ba8c390eaabd250f1f1a526541a75b55))
* **ci:** Skip unsafe module names and reserve build vars ([81e3b3e](https://github.com/Azure/osdu-spi/commit/81e3b3ebe72ece48575e84f8f4fb84822351b531))
* **ci:** Stamp test trees to root pom without testing reactor ([d5ec956](https://github.com/Azure/osdu-spi/commit/d5ec956010fdd733c02e093979142121ed5164d7))

## [1.3.0](https://github.com/Azure/osdu-spi/compare/v1.2.0...v1.3.0) (2026-10-13)


### ✨ Features

* **java:** Resolve Java release from the root pom ([e768fa0](https://github.com/Azure/osdu-spi/commit/e768fa09c845b6b133c157db565c1101c4613e1a))
* **java:** Resolve the Java release from the root pom ([5769f25](https://github.com/Azure/osdu-spi/commit/5769f25864ae035e968bc86984fe4aa0562ca57f))
* **upstream-filter:** Explicit fork_owned tree list ([d060e87](https://github.com/Azure/osdu-spi/commit/d060e871734610fed6d2676b7642560722718e8f))
* **upstream-filter:** Support explicit fork_owned tree list ([b7acddf](https://github.com/Azure/osdu-spi/commit/b7acddffca0bb0f39a08268166e5c7aee300c1ab))


### 🐛 Bug Fixes

* **acceptance:** Prewarm with dependency:resolve, not go-offline ([ddfd9ff](https://github.com/Azure/osdu-spi/commit/ddfd9ff376b1f49a2f41b7a9f55e9541796cba45))
* **acceptance:** Prewarm with dependency:resolve, not go-offline ([8f3c4cf](https://github.com/Azure/osdu-spi/commit/8f3c4cf633ace388c1c6b7ba22c8e3195c1d7f9c))
* **ci:** Apply JAR_FILE and JAVA_VERSION after caller build args ([3458584](https://github.com/Azure/osdu-spi/commit/34585842d320f47f38c8dee16ef40bda059c0d7e))
* **ci:** Read Java version from root pom.xml in image actions ([35f293f](https://github.com/Azure/osdu-spi/commit/35f293f5f9bdf429022906ba981c6bf54b27974c))
* **upstream-filter:** Skip module prefix check with fork_owned ([2c07a39](https://github.com/Azure/osdu-spi/commit/2c07a39c9edbeec778f619a14811393812a4212d))


### 📚 Documentation

* Update JaCoCo plugin version to 0.8.14 ([7166f08](https://github.com/Azure/osdu-spi/commit/7166f08862533c910b2d7ecb36bf55e52cc5e8e2))


### 🔧 Miscellaneous

* **deps:** Bump openjdk/jdk from `ab77e25` to `df29dac` in /build in the docker group ([7382f95](https://github.com/Azure/osdu-spi/commit/7382f9522e5654e0cdb6419b2d7a6745fda32ede))
* **deps:** Bump openjdk/jdk from `df29dac` to `fe3dae3` in /build in the docker group ([bb49a03](https://github.com/Azure/osdu-spi/commit/bb49a034a3dcdaa922a1905e708ec66bde930888))
* **deps:** Bump openjdk/jdk in /build in the docker group ([b2a5913](https://github.com/Azure/osdu-spi/commit/b2a59134080671c924b738675cfb09a9ab6d4d2d))
* **deps:** Bump openjdk/jdk in /build in the docker group ([f39f99b](https://github.com/Azure/osdu-spi/commit/f39f99bd3cba3cbf88cd810c66ce758fa0b2629f))
* **deps:** Bump the docker group across 1 directory with 2 updates ([de6d23b](https://github.com/Azure/osdu-spi/commit/de6d23b8dc51bb7c27288298a3a7ddaef5f9f144))
* **deps:** Bump the docker group across 1 directory with 2 updates ([844b2f9](https://github.com/Azure/osdu-spi/commit/844b2f9a67ea64014286caaa85d0ee32d0f8762e))
* **deps:** Bump urllib3 from 2.7.0 to 2.8.0 in /doc ([ab84d2a](https://github.com/Azure/osdu-spi/commit/ab84d2a74cece663666452bc61b27e43273b99ca))
* **deps:** Bump urllib3 from 2.7.0 to 2.8.0 in /doc ([7e3d598](https://github.com/Azure/osdu-spi/commit/7e3d598079aced4a83c4c17a09f2591162934107))


### 🔨 Build System

* **ci:** Bump jacoco-maven-plugin from 0.8.11 to 0.8.14 ([2994a56](https://github.com/Azure/osdu-spi/commit/2994a56892c517f71d4a6dde032467a11c390d0d))


### ⚙️ Continuous Integration

* **upstream-filter:** Make checkout optional for paths mode ([ac9fc11](https://github.com/Azure/osdu-spi/commit/ac9fc11bc6bb422d89f9e5b8bec976543b0d6bfe))

## [1.2.0](https://github.com/Azure/osdu-spi/compare/v1.1.0...v1.2.0) (2026-10-05)


### ✨ Features

* **acceptance-resolver:** Add descriptor-driven acceptance env resolver ([6cafa60](https://github.com/Azure/osdu-spi/commit/6cafa60bf6ef9611984ccc75b65d5a585d40c858))
* Add borrow, prove, restore deploy lane ([dc3ad07](https://github.com/Azure/osdu-spi/commit/dc3ad074820cfb33d6a644a3071d8ac22be30c35))
* Add entitlements domain fact source ([acbeea4](https://github.com/Azure/osdu-spi/commit/acbeea47f094d7d3861b5c9e1e6c91fb77f9c96c))
* **build:** Enable multi-arch docker image with entrypoint script ([5443d47](https://github.com/Azure/osdu-spi/commit/5443d470b9325ae2ebdf6538db7527ce44a61437))
* **build:** Multi-arch service images on Microsoft Azure Linux base ([7e8caeb](https://github.com/Azure/osdu-spi/commit/7e8caebd27e70b85004799b47e189c7f96d0d97c))
* **cascade:** Enable merge commits and improve auto-merge error reporting ([073cb57](https://github.com/Azure/osdu-spi/commit/073cb57a94d9709769c5a75b2c54a2b36d6d1212))
* **cascade:** Enforce merge-commit method via auto-merge on release PRs ([5c3540c](https://github.com/Azure/osdu-spi/commit/5c3540caed8c0df30aa7481063a2b3faa9b7c74e))
* **ci:** Acceptance test images in the docker lane ([3a235c6](https://github.com/Azure/osdu-spi/commit/3a235c6efb84189a28b4ef1132b4b1b5c189ba7f))
* **ci:** Add acceptance test image build and publish pipeline ([f694f06](https://github.com/Azure/osdu-spi/commit/f694f0670d27231168f76a349377558d6f18fd28))
* **ci:** Add fork repository setup automation with GitHub App token support ([19fbac5](https://github.com/Azure/osdu-spi/commit/19fbac5aa63d2a148c75d90a5597aa415e54c474))
* **ci:** Add self-healing for stale fork_integration divergence ([684b21b](https://github.com/Azure/osdu-spi/commit/684b21b675e38455301c910baea110b4a4a95aa0))
* **ci:** Build a paired schema-load image beside the service image ([4cc63be](https://github.com/Azure/osdu-spi/commit/4cc63be08088c3c1c22aa924c88e25efb49fd9d7))
* **ci:** Build and publish service container images to GHCR ([2e40e87](https://github.com/Azure/osdu-spi/commit/2e40e874a39a2006ba1cd9075abd570423a62311))
* **ci:** Build paired shared-schemas load image ([ade2a66](https://github.com/Azure/osdu-spi/commit/ade2a66598be394a441a01bdcc0675107ac242e9))
* **ci:** Close dependabot bumps that edit upstream-owned files ([047ee51](https://github.com/Azure/osdu-spi/commit/047ee51688deeac1fa4d269297f592c94591de2c))
* **ci:** Decide suite verdicts from surefire and failsafe reports ([ee02d7a](https://github.com/Azure/osdu-spi/commit/ee02d7ac1fe500018f91125937320727b14c8815))
* **ci:** Post validation summary comment on pull requests ([d760477](https://github.com/Azure/osdu-spi/commit/d7604774cf81e3d06939af46b96773f313b5b5a7))
* **ci:** Prove pushed images on the attached stack with a Borrow, Prove, Restore lane ([168588d](https://github.com/Azure/osdu-spi/commit/168588d0ee891cf5b0a884ed8535dd235363167d))
* **ci:** Use GitHub App token for cascade PR creation ([3a3b1ab](https://github.com/Azure/osdu-spi/commit/3a3b1abf5a2cab26897ae2d2d28c6f6b706f3b97))
* Customer-tier mirror-mode syncing forks ([af7770e](https://github.com/Azure/osdu-spi/commit/af7770e4b8bff70427e1015075ea4cf7e327d868))
* **dependabot:** Close bumps that edit upstream-owned poms ([03be09b](https://github.com/Azure/osdu-spi/commit/03be09b43589681c61bd133890659d93acf37825))
* **filter:** Halt when service key is not the module prefix ([2fb31c0](https://github.com/Azure/osdu-spi/commit/2fb31c0fdc508e5e8b5877859520fe6d62229bfe))
* **fork-resources:** Add a fork contributing guide and script license headers ([56c961c](https://github.com/Azure/osdu-spi/commit/56c961cc4a982ededb4e559edf21d9bca90b00e8))
* **fork-resources:** Add fork contributing guide ([08698fa](https://github.com/Azure/osdu-spi/commit/08698faf878d87ed809099ed09d1e1f736485e9a))
* **fork-resources:** Add fork README skeleton ([a98f059](https://github.com/Azure/osdu-spi/commit/a98f0592051a3968fed461d0db78d34b3cba1531))
* **fork-resources:** Make the root README fork-owned and plant a README skeleton at init ([6b377ac](https://github.com/Azure/osdu-spi/commit/6b377ac57aa7ab02e03d669ac17a2cd75ef4a541))
* **ghcr:** Enable GHCR as service image registry for SPI ([5019039](https://github.com/Azure/osdu-spi/commit/5019039b89d5d114250822e7120ff2d24ef5b6b6))
* **init:** Generate filtered fork_upstream and seed azure trees ([2987ed9](https://github.com/Azure/osdu-spi/commit/2987ed97fb852637a5092c4a03c9151ef3e3a698))
* **init:** Generate filtered fork_upstream and seed azure trees ([265d003](https://github.com/Azure/osdu-spi/commit/265d0032154c8bd888a0bb04e6327599be9e05c5))
* **init:** Plant a fork-owned CODEOWNERS and check it on the settings cadence ([58a6c91](https://github.com/Azure/osdu-spi/commit/58a6c91f9d9c9dd08b37177714d3c7ce606c8b12))
* **init:** Plant fork-owned CODEOWNERS template ([1887c4b](https://github.com/Azure/osdu-spi/commit/1887c4bf77824eee6eb7796118b17bc6b5e0d3e5))
* **resolver:** Add a noAccessToken source minted by the lane ([8de0de5](https://github.com/Azure/osdu-spi/commit/8de0de59ae18c2b11070ec5dc318b7d701be43cd))
* **resolver:** Add entitlements domain fact source ([080f0b8](https://github.com/Azure/osdu-spi/commit/080f0b8289d6fc5519aa858531547e23287a280d))
* **resolver:** Add memberToken binding source ([cb729ee](https://github.com/Azure/osdu-spi/commit/cb729ee3618191cf9f6ad5c0160130cc81c82885))
* **resolver:** Add memberToken binding source ([4ff667a](https://github.com/Azure/osdu-spi/commit/4ff667a40ba997c40116112022b5386be5152ce2))
* **resolver:** Add noAccessToken binding source ([1ea37f9](https://github.com/Azure/osdu-spi/commit/1ea37f96b613de69fae51577e48c26535c02f2a8))
* Service descriptor (schema v3) + acceptance resolver action ([855e936](https://github.com/Azure/osdu-spi/commit/855e936ca8ec7a9150a0bb1a4b392f3f9fdfdcaa))
* **settings:** Check CODEOWNERS presence and owner resolution ([bbab70a](https://github.com/Azure/osdu-spi/commit/bbab70a6b74e71df776fb9de2c3670e00c2b8d06))
* **sync:** Add customer-tier mirror mode and fork adoption workflow ([3a776a9](https://github.com/Azure/osdu-spi/commit/3a776a911fe6863c071219067285c5c7fd2eaa07))
* **sync:** Filter upstream syncs to Azure SPI code only ([02aa7dc](https://github.com/Azure/osdu-spi/commit/02aa7dca375eac8d9cea9dc772a13263ff20f501))
* **sync:** Plant missing CODEOWNERS on unchanged template ([671d6dd](https://github.com/Azure/osdu-spi/commit/671d6dde7694dd79ac7a3cebf3278b70d8b2f976))
* **sync:** Remove template files from forks when deleted upstream ([c266bdf](https://github.com/Azure/osdu-spi/commit/c266bdf8ca89b7c131b9c95564d2c916fd0fed3e))
* **sync:** Remove template files from forks when deleted upstream ([f4226b6](https://github.com/Azure/osdu-spi/commit/f4226b6fc225430cd856e496ebc6519360066f96))
* **upstream-filter:** Add generate/verify/stamp/seed engine ([7867576](https://github.com/Azure/osdu-spi/commit/7867576e29251618c280da5092fe821cc9dd9879))
* **upstream-filter:** Generate sync branches via plumbing instead of ([93c5211](https://github.com/Azure/osdu-spi/commit/93c521146b235e9947255b4dd0eb9db28b5091b7))
* **upstream-filter:** Verify injected profiles and modules survive ([a529a70](https://github.com/Azure/osdu-spi/commit/a529a70ec6ff191d5679ba5c04f86754922744f0))


### 🐛 Bug Fixes

* **acceptance-image:** Add sidecar dockerignore for suite build context ([94470d7](https://github.com/Azure/osdu-spi/commit/94470d7def7530a813bd37e302559e2731c8332f))
* **acceptance-image:** Gate push token check on buildable suite ([e64544a](https://github.com/Azure/osdu-spi/commit/e64544a5cc551eb522bceec7240c415315e1f16d))
* **acceptance-image:** Halt when descriptor names a missing suite ([e701432](https://github.com/Azure/osdu-spi/commit/e7014322c57669cfdfc79629c5c0fac685aa6d73))
* **acceptance-resolver:** Guard against non-utf8 input and output ([1906d23](https://github.com/Azure/osdu-spi/commit/1906d239ad52c016a6608a49bfc0e841787e9aba))
* **acceptance-resolver:** Make comment stripping quote-aware ([6903aa0](https://github.com/Azure/osdu-spi/commit/6903aa0eeb654b519bf00b6c8251692929ab874f))
* **acceptance-resolver:** Name unpublished vault as root cause of secret ([ded3369](https://github.com/Azure/osdu-spi/commit/ded33697a4e96134eb226ae92effa3499e57196f))
* **acceptance-resolver:** Pass report path as argv instead of ([7353015](https://github.com/Azure/osdu-spi/commit/7353015472b644b2e889a1fd2f5122814eaea56a))
* **acceptance-resolver:** Reject control chars and unwritable output ([3a9f266](https://github.com/Azure/osdu-spi/commit/3a9f266a4caa659766344e6b034b69b3aacff176))
* **acceptance-resolver:** Reject oversized values and bad placeholders ([9f1f38a](https://github.com/Azure/osdu-spi/commit/9f1f38a2ecf6b85cb1ec7ad6a0ec640b9e8aee7a))
* **acceptance-resolver:** Reject symlinked env-file writes and bad ([409cc16](https://github.com/Azure/osdu-spi/commit/409cc1645b5ad86f6e894cdb199e27ba6b7542f3))
* **acceptance-resolver:** Reject tabs anywhere and add RESOLVER_ prefix ([9736b58](https://github.com/Azure/osdu-spi/commit/9736b580206689729f0282b3393442a6d96ee7e2))
* **acceptance-resolver:** Reject unescaped quotes and long descriptions ([acbbc76](https://github.com/Azure/osdu-spi/commit/acbbc76bf74e68dcab857875d933d8918231effc))
* **acceptance-resolver:** Reject wrong-typed facts and ambient env names ([ea65cc4](https://github.com/Azure/osdu-spi/commit/ea65cc45851a9596621487a1011bc6245401af7a))
* **acceptance-resolver:** Secure env file writes and discard on refusal ([e54ac56](https://github.com/Azure/osdu-spi/commit/e54ac568917207c39a304afa7a6fb2be424640d6))
* **acceptance-resolver:** Treat malformed facts nodes as contract ([a1bf116](https://github.com/Azure/osdu-spi/commit/a1bf116ff4ccf5ef502107a3b918986f34401032))
* **acceptance-resolver:** Validate keyvault fact before use ([38b829a](https://github.com/Azure/osdu-spi/commit/38b829ae5d04b44a255145585f632ec11a7e3f41))
* **acceptance-resolver:** Validate primary flag and UTF-8 encodability ([467eb5e](https://github.com/Azure/osdu-spi/commit/467eb5e1d124b7b63a32bf22a4b27ab9bb438fc3))
* **adopt-fork:** Enable Issues on the fork during adoption ([7ecb7f3](https://github.com/Azure/osdu-spi/commit/7ecb7f359b76b3ee7f3f630caa34174f3692434e))
* **adopt-fork:** Fail fast on unprotected branches after adoption ([665ece2](https://github.com/Azure/osdu-spi/commit/665ece2c2a8bae83846a325e5acf9a4840114e3a))
* **adopt-fork:** Pin sync branches at merge base with upstream ([5c94cba](https://github.com/Azure/osdu-spi/commit/5c94cba15d68e5af4e2fd1d8ca691a0a226b4da9))
* Authenticate kubelogin release requests ([a5410de](https://github.com/Azure/osdu-spi/commit/a5410de619e80114ed7dad4300d334d6f6757212))
* Authenticate kubelogin release requests ([78c79c5](https://github.com/Azure/osdu-spi/commit/78c79c5b2f368c5b9656155ff879bee7ebec1892))
* **cascade:** Enforce merge-commit method on release PRs via auto-merge ([d77997d](https://github.com/Azure/osdu-spi/commit/d77997d2540af262f2d3d0ca487c5c1a71c25a7a))
* **ci:** Add guard for missing tracking issue in sync workflow ([9b0961e](https://github.com/Azure/osdu-spi/commit/9b0961e896ee2af4e15776a22ae0bd0567bb6656))
* **ci:** Add guard to skip issue update when tracking issue is closed ([7975d25](https://github.com/Azure/osdu-spi/commit/7975d256dc2b788df28e0648752603c9463d8182))
* **ci:** Add missing GH_TOKEN to cascade merge step ([978f3b6](https://github.com/Azure/osdu-spi/commit/978f3b67ea0be67376ebd0503f3b58f6ad9824a3))
* **ci:** Analyze template workflows and drop pull_request_target ref ([d3cd529](https://github.com/Azure/osdu-spi/commit/d3cd529266e6d0846d9eb940f4ceba105e4539dd))
* **ci:** Assert deploy-test SERVICE expression with contains ([ff82570](https://github.com/Azure/osdu-spi/commit/ff825704f12d124ae97a8960901b88a17bb7b91e))
* **ci:** Check upstream-filter config on the base tree ([9e635bd](https://github.com/Azure/osdu-spi/commit/9e635bdb7bd7e0496e289c3d09dc3d2438138634))
* **ci:** Clean up untracked files before checking out existing sync branch ([b2ab139](https://github.com/Azure/osdu-spi/commit/b2ab1397c85c0fcb2568c0c47a8d8a7271e028bf))
* **ci:** Clean up untracked files before sync branch checkout ([45185c5](https://github.com/Azure/osdu-spi/commit/45185c5ea1cbf6fe4953d6e8622772636c2a178a))
* **ci:** Correct actions/setup-node SHA pin ([ffb1b73](https://github.com/Azure/osdu-spi/commit/ffb1b7306b2497a3fd1bd8ceade8584a93ba5889))
* **ci:** Correct broken fallback detection in sync-template PR body ([dfb9bbc](https://github.com/Azure/osdu-spi/commit/dfb9bbc7ac4746c7214c96d84e3854fe0d437928))
* **ci:** Deduplicate sync and dependabot builds ([62514e5](https://github.com/Azure/osdu-spi/commit/62514e5ab7599c65215fdc408b73002deba976a6))
* **ci:** Drop the PR-head checkout from docker-build and scan template-workflows before sync ([e23608e](https://github.com/Azure/osdu-spi/commit/e23608ee317e0a42ef2cbf9184de8b313a2606bc))
* **ci:** Enable docker build validation for mirror-mode fork_upstream ([c84a23e](https://github.com/Azure/osdu-spi/commit/c84a23e75d95434c5282dde8ecb1fee79072c375))
* **ci:** Fetch fork PR head via refs/pull instead of head_ref ([7ecbc6a](https://github.com/Azure/osdu-spi/commit/7ecbc6a45b4cc0e137a91eddf36b06f1ed64b55f))
* **ci:** Gate deploy lane on all five onboarding variables ([c8b2bf8](https://github.com/Azure/osdu-spi/commit/c8b2bf863b3ef1aff16306956b8ae66d0543f484))
* **ci:** Gate deploy lane on base_ref for fork_upstream PRs ([2ded02e](https://github.com/Azure/osdu-spi/commit/2ded02e1389efb38296b887b3e53c4a0b8adf19d))
* **ci:** Guard sync deduplication by repository ([cef89bb](https://github.com/Azure/osdu-spi/commit/cef89bb5214639abf6639b57b56d9fbe500a7bd0))
* **ci:** Handle tracking issue closure in sync workflow status updates ([713a29c](https://github.com/Azure/osdu-spi/commit/713a29cb7e96831ecf07f71b278955df8741685b))
* **ci:** Make validate.yml work for external-fork PRs ([5f20ae4](https://github.com/Azure/osdu-spi/commit/5f20ae4759619a8ce79b01df968c070b130290f1))
* **ci:** Pass action path via env in upstream-owned-files ([4ed65f4](https://github.com/Azure/osdu-spi/commit/4ed65f4d2a02dbcec7100df18af9928d2867060e))
* **ci:** Pin deploy lane to descriptor service name ([4efa71b](https://github.com/Azure/osdu-spi/commit/4efa71bd6f1580585efdcd8eae1b873a87ddb1c7))
* **ci:** Pin the deploy lane under the descriptor's service name ([a74d0bc](https://github.com/Azure/osdu-spi/commit/a74d0bc5639888739a1830b8c36d667cf403c1fa))
* **ci:** Prevent cascade self-heal when upstream already merged ([26b6932](https://github.com/Azure/osdu-spi/commit/26b6932b193e38925a47273192086c6e97c4ec3c))
* **ci:** Read port label live in ownership check ([6ae985c](https://github.com/Azure/osdu-spi/commit/6ae985c53ac98af45679012ee2442b39e2560b19))
* **ci:** Remove duplicate pr builds via single-lane routing ([ce1cc2e](https://github.com/Azure/osdu-spi/commit/ce1cc2ee5597f6dc11743deebce10d3f34510757))
* **ci:** Remove failure-state labels on successful cascade completion ([0f6af7c](https://github.com/Azure/osdu-spi/commit/0f6af7cbf489dc7381c94aba4bcf4fcb02a358ee))
* **ci:** Resolve date command execution in PR title ([53e1828](https://github.com/Azure/osdu-spi/commit/53e1828ec7d6571fcc67a570cb1807fbd52bc059))
* **ci:** Resolve descriptor before deploy-gate push checks ([3785b0a](https://github.com/Azure/osdu-spi/commit/3785b0a87eb0fee95d825919e119e61562d030a3))
* **ci:** Resolve race condition in upstream sync issue creation ([1c8a85c](https://github.com/Azure/osdu-spi/commit/1c8a85c580384d94207c684450c77f3bbdec689a))
* **ci:** Restrict owned-files action to pull_request lane ([db45b31](https://github.com/Azure/osdu-spi/commit/db45b311d418c07baacd43594981752229d53b06))
* **ci:** Restrict ownership-check bypass to same-repo branches ([7241fbd](https://github.com/Azure/osdu-spi/commit/7241fbd977da6bdf534ac530993cb29c9c764588))
* **ci:** Skip pr-status comment for fork pull_request runs ([b664c52](https://github.com/Azure/osdu-spi/commit/b664c5210b01b73fc29bf9442ac930724dc414c7))
* **ci:** Skip summary comment for dependabot and dedupe posts ([d096f19](https://github.com/Azure/osdu-spi/commit/d096f195ee5641f423aff9c1d779894ea13c21f6))
* **ci:** Stop presetting INITIALIZATION_COMPLETE in fork setup ([ee89e92](https://github.com/Azure/osdu-spi/commit/ee89e928fc91ab765ddcf6dedf8aa7bcc37d3176))
* **ci:** Stop presetting INITIALIZATION_COMPLETE in fork setup ([2654e6c](https://github.com/Azure/osdu-spi/commit/2654e6c179ada15be758ff86d3f7f7452a6e2887))
* **codeowners:** Derive service prefix from provider azure module ([c7ef2ed](https://github.com/Azure/osdu-spi/commit/c7ef2ed9a798b6c41e0c38733e8905fcb18727db))
* **codeowners:** Report CODEOWNERS with no ownership rule ([793e7f0](https://github.com/Azure/osdu-spi/commit/793e7f044c24586f5c1747d0e8aa0362885b20f2))
* **codeowners:** Skip filter fallback when config just planted ([c8891d1](https://github.com/Azure/osdu-spi/commit/c8891d1c5d8c092d3b4a5c580b82437850b7f5b2))
* **codeowners:** Tailor missing-file guidance to sync mode ([e48e505](https://github.com/Azure/osdu-spi/commit/e48e50577289bef748fcaefd8214d6f255082779))
* **codeowners:** Tighten service key parsing in filter config ([b0cfe74](https://github.com/Azure/osdu-spi/commit/b0cfe741f2ac0c0f22f3cb0dea00e865e0372e2d))
* **codeql:** Analyze GitHub Actions in forks and stop skipping .github changes ([2a4c3e7](https://github.com/Azure/osdu-spi/commit/2a4c3e73074578bbfc5b2d3b536ed840ecdaafaf))
* **codeql:** Analyze GitHub Actions in forks and stop skipping .github changes ([d981a4e](https://github.com/Azure/osdu-spi/commit/d981a4ec49f716306559c2b63437855da758bb35))
* **customer-tier:** Re-enable fork-disabled workflows and stop cache errors failing Docker builds ([1c3f391](https://github.com/Azure/osdu-spi/commit/1c3f39104426b2d2fe51c7320c7c0a6d1c2b0c81))
* Distinguish cleanup lookup failures ([25511dc](https://github.com/Azure/osdu-spi/commit/25511dc0d473b349928df630fa385d598a23c5a6))
* **docs:** Handle Mermaid render failures ([68025a3](https://github.com/Azure/osdu-spi/commit/68025a3480adcd7b481c8a880bb964fcbebeada3))
* **docs:** Render Mermaid through Material lifecycle ([34950df](https://github.com/Azure/osdu-spi/commit/34950df12390385ebbefa769233e4bd6715483ba))
* **docs:** Skip rendered Mermaid diagrams ([2534fe9](https://github.com/Azure/osdu-spi/commit/2534fe936e87c67ee956552b10d0601cb892d76f))
* **docs:** Use Material Mermaid lifecycle ([c066c8a](https://github.com/Azure/osdu-spi/commit/c066c8a6e7e83b3305b4abd480218e2dc6540d7b))
* Drop invented mcp.json and remove dead .vscode plumbing ([125d749](https://github.com/Azure/osdu-spi/commit/125d749f7eafa80559ac7b8a8f43aed169ea1190))
* **filter:** Read the module prefix from upstream and widen the superset ([3152cd7](https://github.com/Azure/osdu-spi/commit/3152cd76451f05f1b6e74d3fc8877bbfd8609f4d))
* Harden upstream sync state management ([5ab4574](https://github.com/Azure/osdu-spi/commit/5ab457435b1ec9734fae7dc2b40d0e493ebd08fe))
* Harden upstream sync state management ([bfaff41](https://github.com/Azure/osdu-spi/commit/bfaff41307b785ee4d5adecfc8d6d03673e1503a))
* **init:** Close inherited template Dependabot PRs ([4aa04c4](https://github.com/Azure/osdu-spi/commit/4aa04c4d803a5da65b30daf5bf72e85e35b74913))
* **init:** Close inherited template Dependabot PRs ([6c9b1ae](https://github.com/Azure/osdu-spi/commit/6c9b1ae8bfccff2602b2d2ddeccf8ddc5afaa8d3))
* **init:** Pin gh commands to fork repository ([14294a4](https://github.com/Azure/osdu-spi/commit/14294a48f5288af3b8e67dd05e241f96253e1f85))
* **init:** Validate CODEOWNERS inputs before planting ([b386596](https://github.com/Azure/osdu-spi/commit/b38659619da3387ec0b2738f7e9ecc5bf52051f5))
* **java-build:** Run clean verify on the coverage path ([e124b6c](https://github.com/Azure/osdu-spi/commit/e124b6c0897b477b1befce74e75426bb768a82f9))
* **java-build:** Run the Maven lifecycle through verify on pull requests ([1837fe6](https://github.com/Azure/osdu-spi/commit/1837fe66f6cdc385b06c06edb33b4264a6ce9277))
* Keep unchanged sync cycles silent ([8dead82](https://github.com/Azure/osdu-spi/commit/8dead8234599f3a1f7db05d510211b063c589361))
* **load-image:** Exchange federated token at Entra v1 endpoint ([747a204](https://github.com/Azure/osdu-spi/commit/747a20423ed267c3bb13774c5edfa08465b90cdd))
* Mint deploy bearer via fresh OIDC exchange ([3d2e509](https://github.com/Azure/osdu-spi/commit/3d2e5099ffe854e0c69ec8ee0153df5f5a986d40))
* Pin docs workflow python to 3.12 ([30811ce](https://github.com/Azure/osdu-spi/commit/30811ceaac067999105b4d19bc379c229829d2b6))
* Preserve canonical sync issue state ([95b9d5f](https://github.com/Azure/osdu-spi/commit/95b9d5f6502ee303b210c27cfd2295831c4d8229))
* Preserve local action on sync validation ([b097e15](https://github.com/Azure/osdu-spi/commit/b097e1519879d6bcc047f01d71fbae064e9b5d46))
* Prevent cascade deadlock from stale fork_integration divergence ([592165c](https://github.com/Azure/osdu-spi/commit/592165c649ca05b008b226f6a53af27760589cf2))
* Reconcile Copilot code review ruleset ([2b72fb8](https://github.com/Azure/osdu-spi/commit/2b72fb87242b1a8c29a0e84950cd90252379ad01))
* **release:** Reorder retag steps and make root .mvn copy optional ([f60bc09](https://github.com/Azure/osdu-spi/commit/f60bc09fd497ad6e87f572dd18c2e34ea8eab118))
* Resolve date rendering in sync template PR title ([91cc929](https://github.com/Azure/osdu-spi/commit/91cc929e9c9f0ba5074771b523f2d7e376b36254))
* Resolve upstream version from default branch in release workflow ([7f994d0](https://github.com/Azure/osdu-spi/commit/7f994d07dfedf31fab9a5543e53de51781af9818))
* Resolve upstream version from the real default branch in release.yml ([45ed8a6](https://github.com/Azure/osdu-spi/commit/45ed8a60e3db973a6050e581819e7e5cdf809f46))
* Restore trailing newline on dependabot.yml ([c688256](https://github.com/Azure/osdu-spi/commit/c6882562217b8d9ecd38f454affee9fa3f09f55c))
* **rulesets:** Paginate ruleset lookup in setup-rulesets ([48d33db](https://github.com/Azure/osdu-spi/commit/48d33db710ee5aa2a81214772e94fc3fb1f548f7))
* **settings:** Detect required config via HAVE_* flags ([9dd8619](https://github.com/Azure/osdu-spi/commit/9dd86199f510824cf85bae49532d22122d5511b3))
* **settings:** Detect required config via HAVE_* flags ([775e10c](https://github.com/Azure/osdu-spi/commit/775e10c14c8ef60419b05746435b9b77d4012731))
* **sync-state-manager:** Fingerprint the generator in the durable cache key ([0fe0516](https://github.com/Azure/osdu-spi/commit/0fe0516cd816bd4806a1f6d343d7932936023421))
* **sync-state-manager:** Ignore sigpipe on stdout debug output ([edfd207](https://github.com/Azure/osdu-spi/commit/edfd20743e907e807c02a1598f072febed70722b))
* **sync-state-manager:** Persist no-op SHA in repository variable ([5e44b35](https://github.com/Azure/osdu-spi/commit/5e44b35ddb3eaf44fe6dc39fdca02e67e05f32c0))
* **sync-state-manager:** Persist upstream SHA for filtered no-op syncs ([342add0](https://github.com/Azure/osdu-spi/commit/342add0c77a460d425bf1140e8bc52660b765ece))
* **sync-state-manager:** Scope durable no-op cache to generation revision ([ee039e1](https://github.com/Azure/osdu-spi/commit/ee039e1abbec5f6c7c95101707d7dffd256a9e65))
* **sync-state-manager:** Send fatal state errors to stderr ([266ec84](https://github.com/Azure/osdu-spi/commit/266ec8475d562ee15fa0f783a43017d36f257584))
* **sync-template:** Force-add template paths ignored by fork gitignore ([9a82287](https://github.com/Azure/osdu-spi/commit/9a8228739949cad027d8c8f3c756eccda591ad05))
* **sync-template:** Force-add template paths ignored by fork gitignore ([763d9b1](https://github.com/Azure/osdu-spi/commit/763d9b137680a648ce541184f2078bb348874ae6))
* **sync:** Avoid sigpipe from piping git log into grep -q ([0fb6b19](https://github.com/Azure/osdu-spi/commit/0fb6b192b51afeec853e664fdab1622ed5fee1cc))
* **sync:** Compute upstream commit range against upstream sha ([3a3cdb2](https://github.com/Azure/osdu-spi/commit/3a3cdb21e570768837f91bedb30910e7113b7e14))
* **sync:** Target fork for GitHub CLI operations ([399b3a2](https://github.com/Azure/osdu-spi/commit/399b3a29a874901c61e8f0b5c68d1d3470f415bb))
* Target fork for gh sync operations ([3e842e4](https://github.com/Azure/osdu-spi/commit/3e842e4bd14d72f8b3c954eb8604287cf0d6983f))
* Update pymdown extensions to 11.0.1 ([995abcd](https://github.com/Azure/osdu-spi/commit/995abcd77b7f1fb21828bba54576ed7586a4234c))
* Update pymdown-extensions to 11.0.1 ([edb0c2e](https://github.com/Azure/osdu-spi/commit/edb0c2e5c494d3beff865561a138081f741ded99))
* **upstream-filter:** Derive service slug from config, ignore inline ([cc6628b](https://github.com/Azure/osdu-spi/commit/cc6628bf72c63de9dbbc9fdc24c6ea329a7d7f13))
* **upstream-filter:** Honor xml comments and force-add ignored files ([22c0f12](https://github.com/Azure/osdu-spi/commit/22c0f12ec967c22720ef0c095c5be646f866f873))
* **upstream-filter:** Materialize tree via read-tree/checkout-index ([611dabd](https://github.com/Azure/osdu-spi/commit/611dabd3ef28e72d6ed928ef4836f2f02f85e229))
* **upstream-filter:** Parse empty indented config blocks correctly ([cc5c52e](https://github.com/Azure/osdu-spi/commit/cc5c52e49dea38770d0025cfdffa00f4391eb366))
* **upstream-filter:** Validate inject profile requires inject verdict ([d8e372b](https://github.com/Azure/osdu-spi/commit/d8e372bd41dea80cf6a2514a72d378b60f000701))
* Validate descriptor-only pull requests ([f45a316](https://github.com/Azure/osdu-spi/commit/f45a31661694d54fae4844d6353a3bf3ae0f43f0))
* Validate descriptor-only pull requests ([8a22962](https://github.com/Azure/osdu-spi/commit/8a2296231c8030e3aa557770d44bcc188809b9e5))
* **validate:** Poll deployability for up to ten minutes ([01f77b3](https://github.com/Azure/osdu-spi/commit/01f77b3fdc9c5bd822c6bc2b2eb2672a2f751f9a))
* **validate:** Retry the pin when another lane borrows first ([e68906c](https://github.com/Azure/osdu-spi/commit/e68906cbbd54a161320bddf0cd583b1fec0441ec))
* **validate:** Validate spi status JSON before reading fields ([45da8ff](https://github.com/Azure/osdu-spi/commit/45da8ff6dfd42b284454d2e32886310cf151bfe0))
* **validate:** Wait for a borrowed environment and report resolver refusals ([1c14512](https://github.com/Azure/osdu-spi/commit/1c14512643d2bfb6afebc5dba41ee963b5a688f7))
* **workflows:** Derive service slug from upstream url not checkout dir ([fafebb1](https://github.com/Azure/osdu-spi/commit/fafebb1f640bd7795037d41d3f69b20c88f026bc))


### 📚 Documentation

* Add deploy lane implementation diagram ([044d2d6](https://github.com/Azure/osdu-spi/commit/044d2d6be6e2592791fe9e3957c6c6b0d79237c0))
* Add fork lifecycle and service descriptor runbooks ([b3d9eec](https://github.com/Azure/osdu-spi/commit/b3d9eec25d74334054531f1812dfa5329b7fa568))
* Add fork lifecycle and service descriptor runbooks ([ebffa7d](https://github.com/Azure/osdu-spi/commit/ebffa7d53daedb47fb4b54a4faf8aead0deb544f))
* Add repository links and update support documentation ([d689ce6](https://github.com/Azure/osdu-spi/commit/d689ce65849ee2fd7f8156a0d49db1892018e399))
* Address review on PR 172 ([e585e2c](https://github.com/Azure/osdu-spi/commit/e585e2c3a621493c3471e05493f007b99d38ea98))
* **adoption:** Correct CODEOWNERS cascade conflict behavior ([c232c14](https://github.com/Azure/osdu-spi/commit/c232c14470b488e34a488ec1e1f45de3f69810b8))
* **adoption:** Document adoption's automatic workflow re-enable step ([e5a4089](https://github.com/Azure/osdu-spi/commit/e5a4089c8984348121ccf401ef84ff05c83f61a5))
* **adoption:** Document schedule-triggered workflow enable steps ([e585dcc](https://github.com/Azure/osdu-spi/commit/e585dcca0deb1e74ee5f18462f5ce3fb48490c6f))
* **adoption:** Document schedule-triggered workflow enable steps ([b2a62ab](https://github.com/Azure/osdu-spi/commit/b2a62abc5357dbf201c6b4e4610f3b475ea7f40f))
* **adr:** Add adr-038 for upstream filter transform ([cdd72f8](https://github.com/Azure/osdu-spi/commit/cdd72f8e43a9ce0f4f4baddc8e4fe5d16c166f5e))
* **adr:** Add ADR-039 for customer-tier mirror sync ([3dd9c11](https://github.com/Azure/osdu-spi/commit/3dd9c1127932a848e1ac2e639b16324527808f3b))
* **adr:** Clarify dependabot fork flow in ADR 026 ([804aec4](https://github.com/Azure/osdu-spi/commit/804aec490d7831039a836c6f91bfc59b3406183e))
* **adr:** Fix drift and cut scaffold sections across the ADR catalog ([210d2f9](https://github.com/Azure/osdu-spi/commit/210d2f97ccab7ce5e6bf745aa24386b4ea0c0d58))
* **adr:** Revise upstream filter design to use scratch git plumbing ([5a1d5c8](https://github.com/Azure/osdu-spi/commit/5a1d5c87b3e62938dab8706aee40192c50beeba4))
* **adr:** Split em dash clause into a sentence in ADR 004 ([0ad9f6c](https://github.com/Azure/osdu-spi/commit/0ad9f6cbb7c1ce7c879bfb35c4d1517020a54fc5))
* Align deploy-test design with the shipped lane ([131272f](https://github.com/Azure/osdu-spi/commit/131272fc5947feb96c57d979b5d0f8326cec3556))
* Align deploy-test design with the shipped lane ([9bdd3d3](https://github.com/Azure/osdu-spi/commit/9bdd3d33afb3931395e93d96e0b95170be045099))
* Align duplicate state storage guidance ([3482ec6](https://github.com/Azure/osdu-spi/commit/3482ec600664fe53c826317fd8d2ad7aec0eed9d))
* Align workflow and architecture guides ([a9736ee](https://github.com/Azure/osdu-spi/commit/a9736eeed6f67838415a2e34e4a805316799e5c8))
* Align workflow and architecture guides with the 1.0 pipeline ([5f48326](https://github.com/Azure/osdu-spi/commit/5f48326c6074bcd56f9d246cde8ce5fff7c35203))
* **ci:** Note GitHub App install step in fork setup dry run ([0270829](https://github.com/Azure/osdu-spi/commit/02708295f2a901d28e4b21d0cddc10b0b7cc42ab))
* Clarify env precedence and portable suite loop ([70b2c20](https://github.com/Azure/osdu-spi/commit/70b2c20d18807c04881a81122f28674b291462cf))
* Clarify expect-flag guidance and reword adr-043 reference ([248e047](https://github.com/Azure/osdu-spi/commit/248e0478b16ddc9745a0d9afebe00ccad9afeae5))
* Clarify fork lifecycle and service descriptor runbooks ([513b9b3](https://github.com/Azure/osdu-spi/commit/513b9b38b2461126950eae42f1f93e81bfd95377))
* Clarify fork-owned Azure source in concepts ([d6e84e2](https://github.com/Azure/osdu-spi/commit/d6e84e28c53e0bb396fc8acbc08dc16ece1ca8a1))
* Clarify fork-owned Azure source in concepts ([88ce277](https://github.com/Azure/osdu-spi/commit/88ce277793c58cb01219bc2b1b6b43a555043492))
* Clarify image name comes from SERVICE_NAME or repository ([3424dc8](https://github.com/Azure/osdu-spi/commit/3424dc89bc6008bd857e1d3027d056d95d2787c8))
* Clarify member and no-access test caller wording ([36cad5d](https://github.com/Azure/osdu-spi/commit/36cad5dd64e3f80dd86c90f2422301cdb61e981c))
* Clarify NO_ACCESS_USER_TOKEN in memberToken wording ([ee6cbac](https://github.com/Azure/osdu-spi/commit/ee6cbac8969dc835224b87813be8c9a5b16c818f))
* Clarify service name slug and secrets requirement ([72357f5](https://github.com/Azure/osdu-spi/commit/72357f527eeeec325a3629ffe7b6b051d88f69c0))
* **codeql:** Describe the skip gate as Markdown-only, not documentation-only ([ace66a1](https://github.com/Azure/osdu-spi/commit/ace66a181911a0b9e78dce9028cbbe8bfdfce20b))
* Correct binding defaults and suite run commands ([2a73bc0](https://github.com/Azure/osdu-spi/commit/2a73bc032d64233bf5ed1c68097d51d6475be3a6))
* Correct Check Paths handling of .spi/ changes ([062ba2a](https://github.com/Azure/osdu-spi/commit/062ba2a932bdcf86737dc388998137d785a09478))
* Correct runbook commands and borrow conditions ([9f29800](https://github.com/Azure/osdu-spi/commit/9f29800b99e29ced38c60e15171fbbb11bf6ffa7))
* Distinguish noAccessToken from the NO_ACCESS_USER caller ([1ae964d](https://github.com/Azure/osdu-spi/commit/1ae964df39043acae467e1e1b63a5606c43dc2ce))
* Document deduplicated validation paths ([0d25aeb](https://github.com/Azure/osdu-spi/commit/0d25aeb153a175e4fc09111ce17534ba653e04be))
* Document memberToken as a descriptor binding source ([827668e](https://github.com/Azure/osdu-spi/commit/827668e58930ce6c629dcd9b40c04f1732f9ea66))
* Drop repository deletion step from fork lifecycle ([ab730ce](https://github.com/Azure/osdu-spi/commit/ab730ce53fc00e118d6c1b323432decc6b0509bb))
* Fix issue links in SUPPORT.md to be repo-relative ([40dea7b](https://github.com/Azure/osdu-spi/commit/40dea7b0e8e99d3e3c3ede50b41593ab76b58aab))
* Fix Mermaid rendering lifecycle ([9c629b5](https://github.com/Azure/osdu-spi/commit/9c629b54bc9dc414978577fb649fbd8114e389be))
* **fork-resources:** Clarify README ownership and sync scope ([536ff62](https://github.com/Azure/osdu-spi/commit/536ff62dd15d0d4cacc8f20d23cc04190697a793))
* **fork-resources:** Keep the README skeleton's configuration table inside the page width ([565b9c9](https://github.com/Azure/osdu-spi/commit/565b9c9937388843392da3d7a7c563759523b68a))
* **fork-resources:** Merge variable and value into one column ([8ca6d28](https://github.com/Azure/osdu-spi/commit/8ca6d28d860a0ab0d3f3202151f55b60c8543424))
* **fork-resources:** Use api-base-path placeholder in README ([e3a5b14](https://github.com/Azure/osdu-spi/commit/e3a5b14be6e685c4176ebcb8248fd51c83426cbc))
* Generalize descriptor example with `<service>` placeholder ([777c540](https://github.com/Azure/osdu-spi/commit/777c5400496eecda80f34669619c19a7c9cb3ef7))
* **github:** Condense workflow and script comments repo-wide ([077800c](https://github.com/Azure/osdu-spi/commit/077800c9dd2e4a71a0f38cac309c73476f3d71f8))
* **github:** Condense workflow and script comments repo-wide ([0c36e75](https://github.com/Azure/osdu-spi/commit/0c36e75d3992a4141cea7b2c35bb68c2aca3625b))
* **java-build:** Move verify rationale next to the mvn call ([76572f5](https://github.com/Azure/osdu-spi/commit/76572f5a3758aa51d801b0d8e06e542be4472070))
* Move package cleanup to repository deletion step ([0ac4524](https://github.com/Azure/osdu-spi/commit/0ac45244f597a5925b2f8461b0478e375aabd841))
* Note openid and legalTag facts now published ([b84ea0f](https://github.com/Azure/osdu-spi/commit/b84ea0f0fbc89613daf165ee241f68768fd6d22c))
* **product:** Add upstream filter implementation plan for ADR-038 ([c50ab97](https://github.com/Azure/osdu-spi/commit/c50ab978a6404e5613f4c2af87a26fe219790fe8))
* **product:** Correct upstream filter file count breakdown ([9f8746c](https://github.com/Azure/osdu-spi/commit/9f8746ca2c5116bc686b95ffe91e619d24a1dd8f))
* Record descriptor fallback and unwired lane parts ([3644400](https://github.com/Azure/osdu-spi/commit/36444005d3aac2105bcc48a6aa4373d5f090aa2c))
* Remove ai-enhanced sync claims, document deterministic behavior ([d5998f1](https://github.com/Azure/osdu-spi/commit/d5998f1d335b670d78224afa71736e0f8724c0df))
* Remove drift and AI-sounding prose from site pages and ADRs ([66ea3e4](https://github.com/Azure/osdu-spi/commit/66ea3e45230849db924e7be4be148b3d20bcbaa6))
* Remove drift, marketing prose, and em dashes from site pages ([597e628](https://github.com/Azure/osdu-spi/commit/597e6287e62161c41a9b1a857904e51232913e35))
* Remove product documentation directory and outdated references ([421ddea](https://github.com/Azure/osdu-spi/commit/421ddea2024cfd7b8677b68899609644a9ae8915))
* Remove unmaintained doc/product directory ahead of 1.0 ([ca4bb65](https://github.com/Azure/osdu-spi/commit/ca4bb65893efbc4c788c3add95591675bd3a2935))
* Update SUPPORT.md and add service links to README ([5469e49](https://github.com/Azure/osdu-spi/commit/5469e4922710e314c8ffe2593589d2bdc4054e25))
* Use array for maven args in suite run example ([aad0f01](https://github.com/Azure/osdu-spi/commit/aad0f018a324637fe5199f65887f31752ceef467))
* **workflows:** Condense build/validate lane routing comments ([3cf0924](https://github.com/Azure/osdu-spi/commit/3cf09246ee606f2c4e35f83e515393abe4e1aa7c))


### 💎 Styles

* **ci:** Add trailing newline to validation summary ([118919f](https://github.com/Azure/osdu-spi/commit/118919f8fef59215bd2de2ac4995eef4eda627f1))
* **validate:** Fix indentation of deploy timeout error block ([2a919eb](https://github.com/Azure/osdu-spi/commit/2a919ebf8bd5e918c3d880040d10c838cb0cb6e4))


### 🔧 Miscellaneous

* **actions:** Remove unused issue-state-manager action ([8f19a6e](https://github.com/Azure/osdu-spi/commit/8f19a6e83d996f30a11efb218ac804464e5fab39))
* **actions:** Remove unused issue-state-manager action ([06959fb](https://github.com/Azure/osdu-spi/commit/06959fb18ebdf18bb54a727ff815cb14ba59e7a0))
* Add Apache 2.0 license headers to scripts ([29902ca](https://github.com/Azure/osdu-spi/commit/29902ca55d9106eaad8bfb19ce11f6343609dc07))
* **ci:** Remove unused Maven credentials ([16ca71b](https://github.com/Azure/osdu-spi/commit/16ca71b571d894c013a5daeb5ba8df78890767fd))
* **ci:** Remove unused Maven credentials ([3119a67](https://github.com/Azure/osdu-spi/commit/3119a6773ab678e8af37c2e46e135bf6a55c92ba))
* **dependabot:** Align fork config with filtered tree ([1704e42](https://github.com/Azure/osdu-spi/commit/1704e421f285a44aacdb1ef80d58789782916bbf))
* **deps:** Bump mkdocs-material from 9.7.0 to 9.7.7 in /doc ([2bf7597](https://github.com/Azure/osdu-spi/commit/2bf7597c171c95c04742cc64c105ef482dff61a7))
* **deps:** Bump mkdocs-material from 9.7.0 to 9.7.7 in /doc ([3af90f2](https://github.com/Azure/osdu-spi/commit/3af90f2807f5abcc499342c4387d790ab82a0866))
* **deps:** Bump openjdk/jdk from `ddb55f5` to `2935b84` in /build in the docker group ([6e7ca03](https://github.com/Azure/osdu-spi/commit/6e7ca03855ec8c780bb1c39e4385ce3e11f5d4f7))
* **deps:** Bump openjdk/jdk in /build in the docker group ([e96a08b](https://github.com/Azure/osdu-spi/commit/e96a08b4e6338981480d55ac65b2dfa314dee44b))
* **deps:** Bump the docker group across 1 directory with 2 updates ([847395f](https://github.com/Azure/osdu-spi/commit/847395f219207b37222626b941c253d3085d2028))
* **deps:** Bump the docker group across 1 directory with 2 updates ([b591e38](https://github.com/Azure/osdu-spi/commit/b591e38a548b733e7dc3e45dea03c78830550d38))
* **deps:** Bump the docker group across 1 directory with 2 updates ([c3c1ed5](https://github.com/Azure/osdu-spi/commit/c3c1ed5b428a9aac59362c7f378320d17f1588a1))
* **deps:** Bump the docker group across 1 directory with 2 updates ([9494611](https://github.com/Azure/osdu-spi/commit/94946118ca6947ffa9cdfea229aeb2f79ed7ace1))
* **deps:** Bump the docker group across 1 directory with 3 updates ([a3d3df7](https://github.com/Azure/osdu-spi/commit/a3d3df797042511e8132d06e200df3afccefabd7))
* **deps:** Bump the docker group across 1 directory with 3 updates ([e9f3a68](https://github.com/Azure/osdu-spi/commit/e9f3a68554cf440b482f66acf5dd6f05c608f786))
* **deps:** Bump the docker group in /build with 2 updates ([d02dda8](https://github.com/Azure/osdu-spi/commit/d02dda8d383fb0e20a229d56ec56104c88082cf0))
* **deps:** Bump the docker group in /build with 2 updates ([a36b5dd](https://github.com/Azure/osdu-spi/commit/a36b5dd80912cf962c0846fa2618a58464ef4e27))
* **fork-resources:** Mark README.md as fork-owned ([8569d45](https://github.com/Azure/osdu-spi/commit/8569d455da5962b5271efa4977520a9077398c7c))
* Remove mvn-mcp-server integration ([03b313b](https://github.com/Azure/osdu-spi/commit/03b313b77a6076121728d7ebb566a43608930da0))
* Remove mvn-mcp-server integration ([175e198](https://github.com/Azure/osdu-spi/commit/175e19891e60ada5311fdcfd6ea50d3b01c1c277))


### ♻️ Code Refactoring

* **acceptance-resolver:** Rename secret_name to kv_name for clarity ([b5658af](https://github.com/Azure/osdu-spi/commit/b5658afcdef33428f6c5d5cf38ef9aeb88ad9e01))
* **acceptance-resolver:** Simplify key vault secret check ([01329fc](https://github.com/Azure/osdu-spi/commit/01329fcb612876bf7aba8e6bbf22e2f74ea88180))
* **ci:** Drop issue creation from dependabot validation ([8500068](https://github.com/Azure/osdu-spi/commit/8500068e7cf2bb988fbb6d29965a382237af31f9))
* **ci:** Improve auto-heal comment formatting in cascade workflow ([1d8cca7](https://github.com/Azure/osdu-spi/commit/1d8cca742aab71a5c7ee3a4f9a9a18a97ece48d7))
* **settings:** Declare required names in arrays ([f1154cf](https://github.com/Azure/osdu-spi/commit/f1154cfa68edc8e3d2cddadc0e54d566c91d236f))
* **workflows:** Remove aipr ai path in favor of deterministic sync ([d347144](https://github.com/Azure/osdu-spi/commit/d34714469f9ecf274626588d55b05aa2b0d544ba))
* **workflows:** Remove the aipr AI path in favor of deterministic descriptions ([6f77527](https://github.com/Azure/osdu-spi/commit/6f775271537f8ff8125ee6c79bb02c4be08f263e))


### 🧪 Tests

* **resolver:** Verify empty fact values treated as missing ([4293c58](https://github.com/Azure/osdu-spi/commit/4293c58702e9423552e40715ec19948d08d3da3a))
* **upstream-filter:** Assert root README is stripped in generate mode ([ed8fe6f](https://github.com/Azure/osdu-spi/commit/ed8fe6f9508a8c9f3bc36ff89cc96cf855a77ebb))


### 🔨 Build System

* **ci:** Update actions/setup-node to latest v6 commit hash ([3296e17](https://github.com/Azure/osdu-spi/commit/3296e175e23c28f506f5e75fe589030648281462))
* **deps:** Bump idna from 3.11 to 3.15 in /doc ([9fca1d2](https://github.com/Azure/osdu-spi/commit/9fca1d2bb8cda3ad8b32d4e6868d3646661f2712))
* **deps:** Bump idna from 3.11 to 3.15 in /doc ([e2a4beb](https://github.com/Azure/osdu-spi/commit/e2a4bebb020afdd521090807144bed7ee5ecfafb))
* **deps:** Bump pygments from 2.19.2 to 2.20.0 in /doc ([09eb9dc](https://github.com/Azure/osdu-spi/commit/09eb9dcfeb235dd6ed6cc07ea909d0a593c20f6b))
* **deps:** Bump pygments from 2.19.2 to 2.20.0 in /doc ([79c79ba](https://github.com/Azure/osdu-spi/commit/79c79ba792d3b6919cc91a94d043fc65add9565a))
* **deps:** Bump pymdown-extensions from 10.16.1 to 10.21.3 in /doc ([52722d8](https://github.com/Azure/osdu-spi/commit/52722d86e9278cd32415410067becd0efecb112c))
* **deps:** Bump pymdown-extensions from 10.16.1 to 10.21.3 in /doc ([ad4897b](https://github.com/Azure/osdu-spi/commit/ad4897bc4dfebc5d887ff73487c15d2f82f04e62))
* **deps:** Bump requests from 2.32.5 to 2.33.0 in /doc ([89058a1](https://github.com/Azure/osdu-spi/commit/89058a11b34f66bc95cde790dce9b732c7ef34a9))
* **deps:** Bump requests from 2.32.5 to 2.33.0 in /doc ([aeb299b](https://github.com/Azure/osdu-spi/commit/aeb299befab9ff0e0bf2798f33133f6912ea1935))
* **deps:** Bump urllib3 from 2.6.3 to 2.7.0 in /doc ([f36faaa](https://github.com/Azure/osdu-spi/commit/f36faaa8807b1be779456363aa826790e1da8ce1))
* **deps:** Bump urllib3 from 2.6.3 to 2.7.0 in /doc ([020de71](https://github.com/Azure/osdu-spi/commit/020de713451a498a280c96eb95b316dc9bb710b3))


### ⚙️ Continuous Integration

* **actions:** Pass expression values through env in composite action scripts ([99a4a27](https://github.com/Azure/osdu-spi/commit/99a4a27ee92bf35c4697ce4033b0a4e910e56611))
* **actions:** Pass expression values through env vars to avoid injection ([44a3680](https://github.com/Azure/osdu-spi/commit/44a3680d6a9c7f454e0aefaaa599cf45192b646d))
* **adopt-fork:** Validate app key and harden shell steps ([ba7fca6](https://github.com/Azure/osdu-spi/commit/ba7fca66c139b4a88772085be3e696b5aafed0f0))
* **codeql:** Add advanced codeql analysis workflow ([002d6f8](https://github.com/Azure/osdu-spi/commit/002d6f83692271837facc474d5b8f39e4d3ba835))
* **codeql:** Guard sarif jq parsing against missing fields ([60c5c71](https://github.com/Azure/osdu-spi/commit/60c5c7121e81bd900e114c58373c44f8057a86ef))
* **codeql:** Pin actions to exact versions and fix tag-object ref ([0edfe34](https://github.com/Azure/osdu-spi/commit/0edfe343721ebdf81dfb2a942b01b76cdebec081))
* **codeql:** Replace default setup with an advanced CodeQL workflow ([652ee9a](https://github.com/Azure/osdu-spi/commit/652ee9a71f31294584ac4212c4aae4eb452fa429))
* Correct setup-node version comment in dev-ci ([c05a1c2](https://github.com/Azure/osdu-spi/commit/c05a1c2e6e5b096e5a7d1f7040e3b1ecf2401eea))
* **docker:** Enable multi-arch builds only on push ([c8114a2](https://github.com/Azure/osdu-spi/commit/c8114a2f49774231c412828573ab7fc2b7bdc2fb))
* Explain skipped docker-push in validation summary ([e1cd05a](https://github.com/Azure/osdu-spi/commit/e1cd05a96418990c2444a72165774bba4def4bf3))
* **java-build:** Assert pr head sha before checkout validation ([bd9d207](https://github.com/Azure/osdu-spi/commit/bd9d20736db35ef15e73c52afbf9fc7dba834fea))
* **load-image:** Hard-code payload paths and add QEMU setup ([b6634ab](https://github.com/Azure/osdu-spi/commit/b6634abc297ac3e62739cec0cf407ba0d0919f18))
* Normalize template-workflow pins and close copilot-setup-steps sync gap ([9a2a202](https://github.com/Azure/osdu-spi/commit/9a2a202b3c40cc00ba7a3077560972b8181625a1))
* Normalize template-workflow pins and close copilot-setup-steps sync gap ([ae46895](https://github.com/Azure/osdu-spi/commit/ae468955a2f846a0c9f8b3c9668fb8b9b92f8d53))
* Pin GitHub Actions version comments and add Dependabot cooldown ([5f7432e](https://github.com/Azure/osdu-spi/commit/5f7432e7ba396bc414bba8f60651751bb13e0a38))
* **template-sync:** Give sync PR titles a conventional prefix ([dc60d5e](https://github.com/Azure/osdu-spi/commit/dc60d5eeb09006bc7341384ba53460359a8536fb))
* **template-sync:** Use conventional prefix for sync pr titles ([5051b2d](https://github.com/Azure/osdu-spi/commit/5051b2dd8cdb83df832ef77a84bf393bb1573d17))
* **validate,build:** One validation lane per pull request ([8f11cc1](https://github.com/Azure/osdu-spi/commit/8f11cc1a42c987dc8e5725475d8ba2dcab65c3f3))
* **validate:** Improve error message and clarify comment gating logic ([4dd5372](https://github.com/Azure/osdu-spi/commit/4dd5372473a42c47aa7ee4555117f20d13a4e494))
* **validate:** Remove local action restoration steps for sync PRs ([3334ac3](https://github.com/Azure/osdu-spi/commit/3334ac3f9c0a0f78d99015d390ac9d57b9fc2ee7))
* **workflow:** Add GITHUB_TOKEN environment variable to merge step ([158f2aa](https://github.com/Azure/osdu-spi/commit/158f2aa14e23656843da5e4ed543ec055d173e3e))
* **workflow:** Plant upstream filter config on resumed runs ([1911f04](https://github.com/Azure/osdu-spi/commit/1911f04ad63af5a139d280506ebb2f44f1a82602))
* **workflows:** Re-enable fork-disabled workflows on adoption ([c603e8c](https://github.com/Azure/osdu-spi/commit/c603e8cae4e7a298c4c7bf2cbb63a91cbea849ba))

## [1.1.0](https://github.com/Azure/osdu-spi/compare/v1.0.2...v1.1.0) (2026-03-03)


### ✨ Features

* **ci:** Add GitHub App private key rotation script ([0ec7fa3](https://github.com/Azure/osdu-spi/commit/0ec7fa347a16b8f9565dd6299229da386db4e8d1))
* **ci:** Add GitHub App private key rotation script ([a01fb57](https://github.com/Azure/osdu-spi/commit/a01fb574fea6bea0e3772faa43c6cf81bd6c32e1))


### 🐛 Bug Fixes

* **ci:** Add proper quoting to git branch validation commands ([abfb36b](https://github.com/Azure/osdu-spi/commit/abfb36bf2f855369d1e2fa525bb36e303fbcbbfa))
* **ci:** Add repository fork check to pull_request_target validation ([92b13ea](https://github.com/Azure/osdu-spi/commit/92b13eaa5b1eb85a93a4944807098998906e384f))
* **ci:** Harden GitHub Actions workflows against supply chain attacks ([e455e26](https://github.com/Azure/osdu-spi/commit/e455e26624a67a0a37c4b26034418d93fbec39c9))
* **ci:** Update Trivy installation URL to use version-specific path ([97c7dd3](https://github.com/Azure/osdu-spi/commit/97c7dd3877ca146573a858a8edd6871842184176))
* **ci:** Upgrade Trivy to v0.69.3 after upstream security incident ([62a7ebd](https://github.com/Azure/osdu-spi/commit/62a7ebd34a3faf454d46f3700eaf778393aa65f6))


### 🔧 Miscellaneous

* **ci:** Pin GitHub Actions to commit SHAs and improve security ([8bff7b3](https://github.com/Azure/osdu-spi/commit/8bff7b3667d488852a5ef20ad87a3f3c61eff420))


### ♻️ Code Refactoring

* **ci:** Improve argument validation and error handling in key rotation script ([20ef855](https://github.com/Azure/osdu-spi/commit/20ef855751c3d9f043b407a29ee5d0b6d8960d3c))
* **ci:** Improve shell variable handling in PR creation action ([67f5893](https://github.com/Azure/osdu-spi/commit/67f5893810e8c7c93085d30b6a825412c8af9351))
* **ci:** Use environment variable for upstream repo URL ([9e1b5d4](https://github.com/Azure/osdu-spi/commit/9e1b5d4c285b93f961ad4415a26769222624e1e4))


### 🔨 Build System

* **ci:** Pin GitHub Actions to commit SHAs for security ([49dce2d](https://github.com/Azure/osdu-spi/commit/49dce2d7f001cafeabbf70b957e2042a0d9dcbdf))
* **ci:** Upgrade Trivy security scanner to v0.69.3 ([5e10f43](https://github.com/Azure/osdu-spi/commit/5e10f43bb48cd770f54df5490acf232be8b60620))

## [1.0.2](https://github.com/Azure/osdu-spi/compare/v1.0.1...v1.0.2) (2026-02-13)


### 🐛 Bug Fixes

* **ci:** Remove bare expression syntax from cascade workflow comments ([a8d2ad8](https://github.com/Azure/osdu-spi/commit/a8d2ad8b5c1b386bd58c9e18fc73943e4654497d))


### 📚 Documentation

* **ci:** Clarify expression substitution terminology in comments ([6447775](https://github.com/Azure/osdu-spi/commit/6447775b0510f0a7e65f3eeab540cc86f35d4525))

## [1.0.1](https://github.com/Azure/osdu-spi/compare/v1.0.0...v1.0.1) (2026-02-13)


### 🐛 Bug Fixes

* **ci:** Prevent shell injection in GitHub workflow issue/PR creation ([ca93968](https://github.com/Azure/osdu-spi/commit/ca9396840e03cab7b70c179e51f58a50ccccbc60))
* **ci:** Prevent shell parsing errors in workflow templates ([8a2f24d](https://github.com/Azure/osdu-spi/commit/8a2f24d4f6ae118cddd0968c463a24a23f092e99))
* **ci:** Replace echo with printf for safer PR body handling ([cf28988](https://github.com/Azure/osdu-spi/commit/cf28988c4fcf4eb21fd2c4f3a809b6c051493cf9))


### 🔨 Build System

* **deps:** Bump urllib3 from 2.6.0 to 2.6.3 in /doc ([149d2de](https://github.com/Azure/osdu-spi/commit/149d2de2ffb0b7eff0faf27db2a8fd324e089715))
* **deps:** Bump urllib3 from 2.6.0 to 2.6.3 in /doc ([9c8d575](https://github.com/Azure/osdu-spi/commit/9c8d575e8cebebbd7bd79f5ae9e087e08d721739))

## 1.0.0 (2025-12-19)


### ✨ Features

* **actions:** Remove label support in pr creation ([22529de](https://github.com/Azure/osdu-spi/commit/22529de1fdce938da3caab1956efa44c7adeeaf5))
* **actions:** Update or add template remote when syncing config ([22529de](https://github.com/Azure/osdu-spi/commit/22529de1fdce938da3caab1956efa44c7adeeaf5))
* Add CodeQL security scanning configuration ([15d5ae1](https://github.com/Azure/osdu-spi/commit/15d5ae1273a9604eaf5e1880e416de7277c5ea5c))
* Add configurable Azure OpenAI model and fix aipr commit authentication ([3085a57](https://github.com/Azure/osdu-spi/commit/3085a570a0e808bc6cd2f485a602c8d486392056))
* **aipr:** Add configurable Azure OpenAI model for PR descriptions ([1753bc6](https://github.com/Azure/osdu-spi/commit/1753bc621d98d8643000aeee0521eecda61d356a))
* **ci:** Add CodeQL summary job for required status checks ([5ebbee7](https://github.com/Azure/osdu-spi/commit/5ebbee7d08712111c883f8c1eedf4a5fed1e2f4d))
* **ci:** Add CodeQL summary job for required status checks ([6daea05](https://github.com/Azure/osdu-spi/commit/6daea05c67bc00d4a8f7a8e759ef561d09f910b5))
* **ci:** Detect label config changes and create human review issues ([b713e65](https://github.com/Azure/osdu-spi/commit/b713e65dd8b3edeadf3d77eb7c2572eb9c10251d))
* **ci:** Implement release-please automation and enhance workflow security ([80640d9](https://github.com/Azure/osdu-spi/commit/80640d96c349bb671ce63c2deb862cb1e4c166b9))
* Implement dual Dependabot configuration architecture ([1748df8](https://github.com/Azure/osdu-spi/commit/1748df8c3c9b8a80a80c71f5a3b2facbb4d27b90))
* **init:** Replace branch protection with repository rulesets ([469e1d4](https://github.com/Azure/osdu-spi/commit/469e1d461b7897218783338b1eefaee128386265))
* **security:** Work to improve OpenSSF Scorecard results ([87e181a](https://github.com/Azure/osdu-spi/commit/87e181a43593d36734c873af9f995d85d6041a0e))
* **template-sync:** Implement duplicate PR prevention for template updates ([dc2e421](https://github.com/Azure/osdu-spi/commit/dc2e4213f36657edc6a7d2cdcbb13e3983e3442b))
* **template:** Enhance template-sync PR handling and actions ([e7ef7ff](https://github.com/Azure/osdu-spi/commit/e7ef7ff4d63c9a1e0e241a2475b77172b21141be))
* **workflows:** Fix template-sync duplicate PRs and fork_integration sync issues ([ce68932](https://github.com/Azure/osdu-spi/commit/ce68932d6fa531e349f1e48b2c8f417413934754))


### 🐛 Bug Fixes

* Add code owners ([18626d6](https://github.com/Azure/osdu-spi/commit/18626d6694378962ef92e0863b96e12e253727b8))
* Add code owners ([cfcbf65](https://github.com/Azure/osdu-spi/commit/cfcbf6595925a2b2f1ec34114dfe3d647cbdbba6))
* Add code owners ([f38fb7f](https://github.com/Azure/osdu-spi/commit/f38fb7fe7483ff0ad58786e870b459328757f746))
* Add CODEOWNERS to cleanup rules during initialization ([55ce2e5](https://github.com/Azure/osdu-spi/commit/55ce2e5fd77852475adf950b078eb8c75cfada9f))
* Add required tools array to MCP server configuration ([5bb507b](https://github.com/Azure/osdu-spi/commit/5bb507b23c45014d5ec2c36422bee9b747562063))
* Add required type property to MCP server configuration ([21e5c52](https://github.com/Azure/osdu-spi/commit/21e5c52955fc8136f7e5c321e95a00f136297d5e))
* Address Copilot PR review comments ([c751f31](https://github.com/Azure/osdu-spi/commit/c751f31185841bea9bdb60c0fd7e9c6873330b2c))
* **aipr:** Use azure/gpt-5-chat model instead of default azure model ([cce0bf1](https://github.com/Azure/osdu-spi/commit/cce0bf1b0b3aa8fd3eeb10107d943951f46cabc9))
* Checkout version ([873b49b](https://github.com/Azure/osdu-spi/commit/873b49b0e1595789671796e0ce93cbeac919bdab))
* **ci:** Add GITHUB_TOKEN to validate workflow and exclude release-please PRs ([508ae5c](https://github.com/Azure/osdu-spi/commit/508ae5c7b31e04fc843d64b788d80a15c25d71de))
* **ci:** Add retry logic and connection timeout for Maven dependency resolution ([3a618e5](https://github.com/Azure/osdu-spi/commit/3a618e50c9944811b2886ef3fc5683dfc90ed570))
* **ci:** Add retry logic and connection timeout for Maven dependency resolution ([f3ed9e7](https://github.com/Azure/osdu-spi/commit/f3ed9e7c7aa4354a8eeea10f5ef6c3e2d6a2f688))
* **ci:** Address review feedback - fix syntax errors and improve error handling ([cd1c8d9](https://github.com/Azure/osdu-spi/commit/cd1c8d978ee37c0b3a602b892ad5f341e9c931f6))
* **ci:** Auto-create template-sync label for brownfield repos ([0f1c239](https://github.com/Azure/osdu-spi/commit/0f1c2396266977112026c3fe050c449881ea1a22))
* **ci:** Correct retry counter increment in Maven dependency resolution ([6a64504](https://github.com/Azure/osdu-spi/commit/6a64504904c0ad4e2db27097f871ec03759c247c))
* **ci:** Detect and fail when CodeQL finds no analyzable languages ([77f15ea](https://github.com/Azure/osdu-spi/commit/77f15ea1a3869c0bb038d4b8fe9ca7faf8f2fcae))
* **ci:** Escape special characters in service name substitution and pin CodeQL action versions ([f30b022](https://github.com/Azure/osdu-spi/commit/f30b0225ddfaad5e447c04dbc30bdd86d2256002))
* **ci:** Improve ruleset creation error handling and API compatibility ([873a778](https://github.com/Azure/osdu-spi/commit/873a77854962c0fdf353c1abd5b5cd712ac5e7c4))
* **ci:** Improve shell variable quoting and regex pattern in codeql workflow ([0b4d145](https://github.com/Azure/osdu-spi/commit/0b4d145280ee7ee177013acbe23cf4cc3414bde1))
* **ci:** Improve workflow deployment error handling and logging ([aa21e37](https://github.com/Azure/osdu-spi/commit/aa21e372057de99b0bc2751dac91421f460fdc15))
* **ci:** Initialize RULESET_FAILED flag in create_ruleset function ([d033a85](https://github.com/Azure/osdu-spi/commit/d033a853180d0afd2ddb56c3b3a530d342b216f4))
* **ci:** Preserve setup scripts before cleanup in init workflow ([5c831df](https://github.com/Azure/osdu-spi/commit/5c831dfce61dfb3bf6684209e766c4cce5faffc9))
* **ci:** Preserve template files before cleanup in initialization workflow ([3817121](https://github.com/Azure/osdu-spi/commit/3817121ee4dba62fe83c36dc2324ac161f29aa12))
* **ci:** Remove incorrect RULESET_FAILED assignment in error handling ([c67ef47](https://github.com/Azure/osdu-spi/commit/c67ef470f4406beca0a93039f4818b442218585e))
* **ci:** Remove pip/doc dependabot config to prevent fork caching issues ([5223583](https://github.com/Azure/osdu-spi/commit/52235833047e2144229d9ba95bda4f7b357789f7))
* **ci:** Remove pip/doc ecosystem from dependabot to prevent fork caching issues ([57a8866](https://github.com/Azure/osdu-spi/commit/57a886642bb4dad3b9aa1104f7d90fad6c6d2285))
* **ci:** Remove update restriction from default branch ruleset ([2be9b58](https://github.com/Azure/osdu-spi/commit/2be9b58d3760a1d014103a7644ee21116e71c8f5))
* **ci:** Resolve dependabot sync conflicts and improve copilot setup resilience ([d81e48e](https://github.com/Azure/osdu-spi/commit/d81e48e049d8889f8bd3103a63644d45d32b75d9))
* **ci:** Resolve dependabot validation errors and add service name detection ([6e209d3](https://github.com/Azure/osdu-spi/commit/6e209d34be39593b2e3e97ae937c726ae5cffa8e))
* **ci:** Resolve workflow deployment timing and authentication issues ([7a4619a](https://github.com/Azure/osdu-spi/commit/7a4619acab1cd3b6b1fa5a335477f1af7f4e4333))
* **ci:** Resolve workflow push authentication with GH_TOKEN ([e4d9bae](https://github.com/Azure/osdu-spi/commit/e4d9bae3519920350122a03d2078b9d9d2d94980))
* **ci:** Restore template-sync duplicate PR prevention ([8c56c75](https://github.com/Azure/osdu-spi/commit/8c56c75317a5470dc91fe757bcbc268867edfc37))
* **ci:** Use GitHub App token in sync workflow ([73f6c45](https://github.com/Azure/osdu-spi/commit/73f6c455eac50e1119125b838f999ac7fb656634))
* **codeql:** Use build-mode none for all languages ([160964a](https://github.com/Azure/osdu-spi/commit/160964a57c164ac3af3dc5ef8fa9f819ed161903))
* **codeql:** Use compact JSON output to fix language detection failures ([a59b3e6](https://github.com/Azure/osdu-spi/commit/a59b3e6e2f08c3c0d014511ca7dc200fb46bc5bf))
* **codeql:** Use compact JSON output to fix language detection failures ([04b1c82](https://github.com/Azure/osdu-spi/commit/04b1c82744de053aec83180a9944175479262c42))
* **codeql:** Use manual build for multi-module Maven projects ([b61bba0](https://github.com/Azure/osdu-spi/commit/b61bba07d8a154c7330cf595dab45e337d30d251))
* Correct aipr command syntax and add installation to sync-template workflow ([2224ccf](https://github.com/Azure/osdu-spi/commit/2224ccf456d67e7a8e14a5e5a8753119af8f0e6e))
* Correct GitHub App token action SHA ([83277f0](https://github.com/Azure/osdu-spi/commit/83277f041419d65ea42a83aae92e1745213d9c73))
* Enable release automation via GitHub App ([de52be3](https://github.com/Azure/osdu-spi/commit/de52be31362c58091399f57ac1251314ae4347a6))
* Ensuring the proper model is used ([bf9efa7](https://github.com/Azure/osdu-spi/commit/bf9efa7be2ff4b37823da2f65cfec8d93d0f9da4))
* Ensuring the proper model is used ([60aab63](https://github.com/Azure/osdu-spi/commit/60aab63deac5bb8bfe3c077c946e960f32a8b0c4))
* Pin pip dependencies by hash for supply chain security ([178b86d](https://github.com/Azure/osdu-spi/commit/178b86d4d189b8c3478b612c1b1eadee040590bb))
* Redesign sync-config-applier to work with private template repos ([fe347f8](https://github.com/Azure/osdu-spi/commit/fe347f8331b894758e841d0c3ccc89b67c2537d7))
* Remove invalid GitHub Advanced Security status check from ruleset ([ebb0790](https://github.com/Azure/osdu-spi/commit/ebb079086de6588d1f79c981c41730d4bdde0555))
* Remove Python from template CodeQL scan ([59fc79e](https://github.com/Azure/osdu-spi/commit/59fc79ec84264d3dd22af1e1db3a4df3179bc029))
* Replace PAT authentication with GitHub App tokens in template workflows ([c7e1e2d](https://github.com/Azure/osdu-spi/commit/c7e1e2d8b32a29e7beb2474d9f47d060443e39ea))
* Restore local actions before sync-config-applier ([536c841](https://github.com/Azure/osdu-spi/commit/536c841b39a143e3adc38e3307bed8f808679675))
* Restore local actions before sync-config-applier ([ed88979](https://github.com/Azure/osdu-spi/commit/ed889795cfa106448bebfb1e4b6cb310c43c11b8))
* **review:** Address PR review comments ([34b1ff7](https://github.com/Azure/osdu-spi/commit/34b1ff7ae13495a54784bab6f1af7cc4f1e2ddb2))
* **scorecard:** Use approved codeql-action v3.30.6 for workflow verification ([3a74022](https://github.com/Azure/osdu-spi/commit/3a7402204d5a7a8ff3c0fa6598fa1a37bb13bb67))
* **sync:** Add dependabot and release-please config to template sync ([6cd7f68](https://github.com/Azure/osdu-spi/commit/6cd7f68e3322bb9771c0b5a203689a5edb37e71b))
* **sync:** Improve error detection to prevent aipr error messages in PR descriptions ([cad0c50](https://github.com/Azure/osdu-spi/commit/cad0c50ecb588fd122ef96993a857e7dfaf2b14c))
* Use correct version tag for create-github-app-token action ([b4d4b57](https://github.com/Azure/osdu-spi/commit/b4d4b57a93dc0048314cf6cb48b6b9e1f2c0159a))
* **validate:** Replace deprecated ebiny action with amannn/action-semantic-pull-request ([eb93d0a](https://github.com/Azure/osdu-spi/commit/eb93d0a963597896bfb9ba968948f78a44a0ffc6))
* **validate:** Skip java-build for sync PRs targeting fork_upstream ([7d82191](https://github.com/Azure/osdu-spi/commit/7d8219140f04ec9d5a4e92cc4c7789e5cdaf8ca8))


### ⚡ Performance Improvements

* **codeql:** Add path filters to skip non-code changes ([f7ca158](https://github.com/Azure/osdu-spi/commit/f7ca1584f5dd714018003d6fcd473a42fe7dec2e))
* **codeql:** Add path filters to skip non-code changes ([e0d2fb8](https://github.com/Azure/osdu-spi/commit/e0d2fb835441a55033388901b99f779e5daa5463))


### 📚 Documentation

* Add clarifying comments for Copilot review suggestions ([573376c](https://github.com/Azure/osdu-spi/commit/573376c401d55e5b918e1dbf0e32894ff898ae60))
* **adr:** Add CodeQL summary job pattern for required status checks ([9b986d1](https://github.com/Azure/osdu-spi/commit/9b986d189ceeb656d40acb4769533a6a5183630f))
* **adr:** Add GitHub App authentication strategy decision ([aa04584](https://github.com/Azure/osdu-spi/commit/aa0458409af1b9fc36190b0cba9852ebfa2970ee))
* **ci:** Clarify template repository usage and local actions restoration ([1036be1](https://github.com/Azure/osdu-spi/commit/1036be1a100a4c861061c82a5236d54da47f8f6e))
* **ci:** Document dependabot schedule strategy and sync design ([49d4e09](https://github.com/Azure/osdu-spi/commit/49d4e09b057a1f8792492b414def0662852fec08))
* **ci:** Remove redundant workflow deployment comment ([d51cf8f](https://github.com/Azure/osdu-spi/commit/d51cf8fcd08dcbd20dfce09ec5e05640bfef113f))
* **ci:** Simplify workflow comments for clarity ([712401f](https://github.com/Azure/osdu-spi/commit/712401f2b966534bd1ea6b460ae7fbbd0cfe0a9e))
* **ci:** Update template_repo_url description for clarity ([06f23f4](https://github.com/Azure/osdu-spi/commit/06f23f4905e74f294978cdc4583d139b557d72f0))
* **dependabot:** Switch schedule to daily for faster rebasing ([5ac82ed](https://github.com/Azure/osdu-spi/commit/5ac82ed3443ab2e988a21f988f603be010821f13))
* Fix grammar and hyphenation in documentation ([e11bf62](https://github.com/Azure/osdu-spi/commit/e11bf62ecc471690e4549566e83da7d97690ffe7))
* Remove OPENAI_API_KEY references from initialization workflow ([3ed53ff](https://github.com/Azure/osdu-spi/commit/3ed53ff72c3866d529027bbb711251a5870f0dc3))
* Reorganize and align documentation structure ([136692e](https://github.com/Azure/osdu-spi/commit/136692e07352b5654861e824f697d03ad7f4baa6))
* Simplify MCP server configuration and improve ADR formatting ([fafa34c](https://github.com/Azure/osdu-spi/commit/fafa34c0965dba28fa09f562206732983caa14f2))
* Simplify MCP server configuration and improve ADR formatting ([21c70de](https://github.com/Azure/osdu-spi/commit/21c70dedf23ccecb224287138383f175bc7f33e1))
* **structure:** Reorganize documentation into product and source directories ([566db3e](https://github.com/Azure/osdu-spi/commit/566db3e6211c7513f1e2a754417d59c43b532b1e))
* **terminology:** Update Azure OpenAI references to Azure Foundry ([704563a](https://github.com/Azure/osdu-spi/commit/704563a28a5262970efc4f4dfcd8965645674f2e))
* Update AI documentation to reflect Azure-only approach ([091c844](https://github.com/Azure/osdu-spi/commit/091c8440da812e70b2df63390a2fc11a5a7c7cca))
* **workflows:** Add inline comments explaining token usage and permissions ([b30364a](https://github.com/Azure/osdu-spi/commit/b30364a39e1261cf724a2a949518eb6cf01086c4))


### 💎 Styles

* **ci:** Remove emoji characters from workflow output messages ([9f40fde](https://github.com/Azure/osdu-spi/commit/9f40fde5135d215ee090dac8712dac81b3310620))


### 🔧 Miscellaneous

* **ci:** Enhance dependabot coverage and upgrade to daily syncs ([e3aec82](https://github.com/Azure/osdu-spi/commit/e3aec8278d9fccef17cdff1fa9fe0ebda0218fef))
* **ci:** Remove CodeQL code scanning requirement from branch ruleset ([d3945c9](https://github.com/Azure/osdu-spi/commit/d3945c94b3a9162cb3287d2f5d938684d96967c0))
* **ci:** Remove dependabot ignore patterns for testing directories ([62027e1](https://github.com/Azure/osdu-spi/commit/62027e1266062b5b05797277e20a3149c02bc008))
* **ci:** Remove update rule from default branch ruleset ([0189667](https://github.com/Azure/osdu-spi/commit/01896679398dd8032165883c67f9c95a6a56708c))
* **ci:** Simplify dependabot config and add service name detection ([f8ae112](https://github.com/Azure/osdu-spi/commit/f8ae112f531282337dc345394b9c88b55ee61d84))
* **ci:** Update release-please-action to latest version ([8d880dd](https://github.com/Azure/osdu-spi/commit/8d880dd50b33080cb120139c438699eb14efc9e3))
* **ci:** Update release-please-action to latest version ([4f026e3](https://github.com/Azure/osdu-spi/commit/4f026e376cf97ff829d5e87746803ae27c111bdf))
* **config:** Exclude CODEOWNERS from fork sync ([5dc2a0d](https://github.com/Azure/osdu-spi/commit/5dc2a0dcefe3691b1c846ba8e8a8f11332cd3a53))
* **config:** Move CODEOWNERS to exclusions list ([92c5c7b](https://github.com/Azure/osdu-spi/commit/92c5c7b6c8447eadb00fbc3e3b176de2ba4635d4))
* **dependabot:** Add exclude-paths to skip non-Azure providers ([41f4588](https://github.com/Azure/osdu-spi/commit/41f4588670f13c83b4eebb65bc20d9affa7e8926))
* **dependabot:** Exclude provider-* and test paths from updates ([0952b12](https://github.com/Azure/osdu-spi/commit/0952b126fa3f53e05bc53210fc29ecd1a3c3180e))
* **deps:** Separate dependabot concerns between template and forks ([4c24e61](https://github.com/Azure/osdu-spi/commit/4c24e61d0e20e87e80de63593a061f10f0208b8a))
* Merge main with init workflow refactoring ([713aad0](https://github.com/Azure/osdu-spi/commit/713aad037c7fa28ed6f3289755f36d8f3235682a))
* **release-please:** Switch release-type to simple in config ([47d2cd1](https://github.com/Azure/osdu-spi/commit/47d2cd18f6a93b2024cedd9cedb455054c253542))
* Remove custom CodeQL workflow in favor of GitHub Advanced Security ([6bb61fd](https://github.com/Azure/osdu-spi/commit/6bb61fdd6c1055873a9f2344ed038636e6c62b37))
* **sync:** Exclude CODEOWNERS from template synchronization ([fe4cf3d](https://github.com/Azure/osdu-spi/commit/fe4cf3d0cbbcb4d7b5363952515dbf223b938bd4))


### ♻️ Code Refactoring

* **ai:** Remove meta-commit strategy and update to gpt-5-chat ([15015ef](https://github.com/Azure/osdu-spi/commit/15015ef24d982d8b13128df4a9d4f5322c02172d))
* **ai:** Standardize on Azure OpenAI ([919fb80](https://github.com/Azure/osdu-spi/commit/919fb80123620ab7d7d85ccc43adcf439efc7f4f))
* **ai:** Standardize on Azure OpenAI, document sync.yml extraction constraint ([c5e1236](https://github.com/Azure/osdu-spi/commit/c5e12365d2c91fb2450280e9b5ff3f0a1cde0ae4))
* **ci:** Defer workflow deployment to post-merge step ([6fb3322](https://github.com/Azure/osdu-spi/commit/6fb332293c5ae3fc807bcdf54209594141326def))
* **ci:** Extract ruleset creation into reusable function ([4ce14e2](https://github.com/Azure/osdu-spi/commit/4ce14e2372b24cd0b4585081aa7ec123a5fb9026))
* **ci:** Reorder workflow steps for logical security setup sequence ([4881115](https://github.com/Azure/osdu-spi/commit/4881115c67c08e4e3eafc4fc023611a33fb42dbd))
* **ci:** Separate dependabot concerns between template and forks ([73e91df](https://github.com/Azure/osdu-spi/commit/73e91df85a72172a80a1cc25a81bdb4656c132b5))
* **codeql:** Use build-mode none for Java to avoid duplicate builds ([fdff5a9](https://github.com/Azure/osdu-spi/commit/fdff5a9f4f9b91699f2439bc9628b0ac785ca8dd))
* Extract workflow scripts into testable composite actions ([ff38662](https://github.com/Azure/osdu-spi/commit/ff3866252a6ef39a0707da698ded2acb8abcccc6))
* Extract workflow scripts into testable composite actions ([be15da2](https://github.com/Azure/osdu-spi/commit/be15da2d4a3a24ef1b3d5635fed9caabd7762033))
* Init workflows ([8fd7eb6](https://github.com/Azure/osdu-spi/commit/8fd7eb6dce33237f0e8b33a852bb7c759544a226))


### 🔨 Build System

* **ci:** Bump github/codeql-action from 3.30.6 to 4.30.9 ([158e750](https://github.com/Azure/osdu-spi/commit/158e750aceab69b92e01124b0c3f915e90df7be2))
* **ci:** Downgrade codeql-action from v4 to v3.30.6 ([94a8b6b](https://github.com/Azure/osdu-spi/commit/94a8b6b4811c14d07c430ac41c0a77573ceea542))
* **ci:** Update codeql-action to v4.30.9 ([d1ae9dc](https://github.com/Azure/osdu-spi/commit/d1ae9dcd82878737f586995e390acdd403f7470b))
* **ci:** Update create-github-app-token action to v2.1.4 ([6a8c3e4](https://github.com/Azure/osdu-spi/commit/6a8c3e4dcf47f8cbc81aa14a4aa259fee4ea49d8))
* **ci:** Upgrade actions/setup-node from v5 to v6 ([e9c9330](https://github.com/Azure/osdu-spi/commit/e9c9330b6d7a623ddfa59b9abd2b11d5e4de2a50))
* **ci:** Upgrade actions/setup-node from v5 to v6 ([1125ac1](https://github.com/Azure/osdu-spi/commit/1125ac1d6e19328daee821fa97e1aa7041a30c24))
* **ci:** Upgrade actions/upload-artifact to v5.0.0 with SHA pinning ([64ff002](https://github.com/Azure/osdu-spi/commit/64ff002b508f1fa8bc7efb5a55ae953755543bcd))
* **ci:** Upgrade CodeQL action from v3 to v4 ([56cb846](https://github.com/Azure/osdu-spi/commit/56cb846e52f02001e4db786ba9e5594a41232a52))
* **deps:** Bump actions/checkout from 4 to 5 ([f3666c0](https://github.com/Azure/osdu-spi/commit/f3666c025322a9655416b1e5645f4a229ad6d7ce))
* **deps:** Bump actions/checkout from 4 to 5 ([0b2c1f7](https://github.com/Azure/osdu-spi/commit/0b2c1f7484150eb1df12c5cfc5a4aa2b71d97d08))
* **deps:** Bump actions/setup-node from 4 to 5 ([a3fb99d](https://github.com/Azure/osdu-spi/commit/a3fb99d8f8a24438270da39121f599f19b2e8d88))
* **deps:** Bump actions/setup-node from 4 to 5 ([40dce5d](https://github.com/Azure/osdu-spi/commit/40dce5d909bd25dcf4f94f8554440ef13b14e47b))
* **deps:** Bump actions/setup-node from 4.1.0 to 5.0.0 ([cb37cca](https://github.com/Azure/osdu-spi/commit/cb37ccaf41bdbe486f311763cb3abf1a6a4fbb8c))
* **deps:** Bump actions/setup-node from 4.1.0 to 5.0.0 ([aff30b9](https://github.com/Azure/osdu-spi/commit/aff30b9c220a0f5f319f7acf97b5ea99d504ce69))
* **deps:** Bump actions/setup-node from 5.0.0 to 6.0.0 ([28102f8](https://github.com/Azure/osdu-spi/commit/28102f8cad2c56fb8858c19478f98b9ac34c2107))
* **deps:** Bump actions/setup-node from 5.0.0 to 6.0.0 ([b267aba](https://github.com/Azure/osdu-spi/commit/b267aba6be01e7a4570207454848926ece9d09c9))
* **deps:** Bump actions/setup-python from 5 to 6 ([1191967](https://github.com/Azure/osdu-spi/commit/1191967eaa1466498cdf9ceb64fb69e6dc34ffc2))
* **deps:** Bump actions/setup-python from 5 to 6 ([5977c95](https://github.com/Azure/osdu-spi/commit/5977c95e50804174019934540a75b6114fb663ab))
* **deps:** Bump github/codeql-action from 4.30.9 to 4.31.0 in the github-actions group ([56e8e28](https://github.com/Azure/osdu-spi/commit/56e8e28fc652d8d8b742bc704142abbfd7ee0b29))
* **deps:** Bump github/codeql-action in the github-actions group ([79d8d7d](https://github.com/Azure/osdu-spi/commit/79d8d7dea093527fdb0f8a80287687401cc57428))
* **deps:** Bump the mkdocs group in /doc with 2 updates ([3d9b857](https://github.com/Azure/osdu-spi/commit/3d9b8578f2625e892553705363df976ad7ada1bc))
* **deps:** Bump the mkdocs group in /doc with 2 updates ([f80505b](https://github.com/Azure/osdu-spi/commit/f80505b98e4cb1c4497e8533945e9b7b31177c2c))
* **deps:** Bump urllib3 from 2.5.0 to 2.6.0 in /doc ([7cb8bfd](https://github.com/Azure/osdu-spi/commit/7cb8bfdb6bae4d2c8b8def23c7e04c33ec439d76))
* **deps:** Bump urllib3 from 2.5.0 to 2.6.0 in /doc ([fcf7d53](https://github.com/Azure/osdu-spi/commit/fcf7d53382a49875907b346bf57cb276315c2d0e))
* **docs:** Add pinned dependencies with hash verification ([3d688d7](https://github.com/Azure/osdu-spi/commit/3d688d7ecff9456362e2fc280893febcf2d0acd7))


### ⚙️ Continuous Integration

* **create-enhanced-pr:** Pass PR_LABELS to gh pr create ([c239fb5](https://github.com/Azure/osdu-spi/commit/c239fb56557e1761b2e835424e345fa2bb2d8494))
* **dependabot:** Configure patch-only updates and group rules ([da9b295](https://github.com/Azure/osdu-spi/commit/da9b29559abdccf36ef3be82f3085124a48e155b))
* **dependabot:** Patch-only updates with grouped dependencies ([7e384b5](https://github.com/Azure/osdu-spi/commit/7e384b5833c2207a2e975567e30d153d925a9942))
* **dependabot:** Switch maven schedule from weekly to daily ([8ba69b3](https://github.com/Azure/osdu-spi/commit/8ba69b370f853e0a590e9dc0e896c64f6f244b6f))
* **dependabot:** Switch schedule to daily ([b6998a3](https://github.com/Azure/osdu-spi/commit/b6998a37626c2e1bef9251e93de9e831534540dd))
* Fix CodeQL auto-trigger for template-sync and release PRs ([509311b](https://github.com/Azure/osdu-spi/commit/509311b52b03c66ec5bceb304662486a7c0e55d2))
* **github:** Enforce code owner and last push approval requirements ([845f987](https://github.com/Azure/osdu-spi/commit/845f987bb8fc19832b18a40b652c20929bdce229))
* Improve OSSF token permissions security ([d14dcc9](https://github.com/Azure/osdu-spi/commit/d14dcc9b312a55ba81f7b90394a9269833471823))
* **release:** Add GitHub App token generation for release workflow ([ed3623f](https://github.com/Azure/osdu-spi/commit/ed3623fc73e33ef3d72f4b5548878dcbc675e029))
* **release:** Use GitHub App token for release-please authentication ([5e950e5](https://github.com/Azure/osdu-spi/commit/5e950e5069398d2394468b3121c7e6064225b57b))
* **rulesets:** Remove GitHub Advanced Security status check requirement ([93da459](https://github.com/Azure/osdu-spi/commit/93da45991df0f30081ef4bb97cf45fa1b836dbee))
* **scorecard:** Pin upload-artifact action to commit hash for security ([fb3872a](https://github.com/Azure/osdu-spi/commit/fb3872a2d2f95b2454a5eb9c7c34bef0b288868a))
* **security:** Add OpenSSF Scorecard workflow ([50b779a](https://github.com/Azure/osdu-spi/commit/50b779afe05746eaf223db7eaeb38558eb762900))
* **security:** Add OpenSSF Scorecard workflow for security analysis ([924b775](https://github.com/Azure/osdu-spi/commit/924b775582881ecf0e4dfebd932bed1feea210ea))
* Update sync template to process dependabot and release config ([7ee692b](https://github.com/Azure/osdu-spi/commit/7ee692bf9b5a400b5e8a05caa2acd978e26956d6))
* Use GitHub App token for release-please to trigger workflows ([7bff199](https://github.com/Azure/osdu-spi/commit/7bff199bdeee7ec819e0b947be6e45a4b47cca29))
* **validate:** Adjust java-build to skip dependabot and fork_upstream sync prs ([fb62224](https://github.com/Azure/osdu-spi/commit/fb622242605b3b069d3f7059ab29ded7f4ee2221))
* **validate:** Enable sync PR validation by restoring local actions ([fe4a1c1](https://github.com/Azure/osdu-spi/commit/fe4a1c190edf45e233456bd913d5fc76ea659495))
* **validate:** Enable sync PR validation by restoring local actions ([e48e9a3](https://github.com/Azure/osdu-spi/commit/e48e9a313b0d4a296c8faac5a24c7605cb52f994))
* **validate:** Remove skip of fork_upstream sync PRs from java-build ([e48e9a3](https://github.com/Azure/osdu-spi/commit/e48e9a313b0d4a296c8faac5a24c7605cb52f994))
* **workflow:** Refine PR gating in validate workflow ([986c589](https://github.com/Azure/osdu-spi/commit/986c589e78c9b2afdbd7a49fe01391e4df7a63fd))
* **workflow:** Reorder branch protection and security setup steps ([4cbd080](https://github.com/Azure/osdu-spi/commit/4cbd08021339d58fe885424ea25e62eabc34feac))
* **workflows:** Add dynamic path filtering to CodeQL workflow ([0f52809](https://github.com/Azure/osdu-spi/commit/0f52809f67e1a6b2b81dd33e7f250dab9676ebc2))
* **workflows:** Align azure openai env vars across templates ([b65404f](https://github.com/Azure/osdu-spi/commit/b65404f7db9b2cb8927edf9a63aaa4c9016ae1a9))
* **workflows:** Improve error handling in copilot setup workflow ([5f3ca82](https://github.com/Azure/osdu-spi/commit/5f3ca8289e060fad86e22264e4e86d65f2723a6e))
* **workflows:** Move permissions to job level for security best practices ([39d7c9f](https://github.com/Azure/osdu-spi/commit/39d7c9f4245ec8affec74f0ce996ac5b96a7dd1d))
* **workflows:** Pin GitHub App token action to commit SHA ([5c9e015](https://github.com/Azure/osdu-spi/commit/5c9e0151d024921afba635eaca445d09a24d7522))
* **workflows:** Replace GH_TOKEN with GitHub App authentication ([b244458](https://github.com/Azure/osdu-spi/commit/b244458de1dd866303290892f66402c2b86b3646))
* **workflows:** Replace PAT authentication with GitHub App tokens ([5d05234](https://github.com/Azure/osdu-spi/commit/5d05234370b47ef5259a7708cd94641be76e9618))
* **workflows:** Update template-sync workflows and docs ([f40c2f8](https://github.com/Azure/osdu-spi/commit/f40c2f80d2e27e51b506185d46234e2adba20da0))
* **workflow:** Switch to github app token for sync workflow ([29dba85](https://github.com/Azure/osdu-spi/commit/29dba855e697bd88451c40b2fa3cfde536da073d))
