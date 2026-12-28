# Private Toolshop copy

The `preprod` environment: the only place for load tests, generated requests and admin changes.

```bash
docker compose -f test_runner/docker/preprod/compose.yaml up -d --wait
uv run pytest --env preprod
docker compose -f test_runner/docker/preprod/compose.yaml down
```

- Shop: <http://localhost:4200>. API: <http://localhost:8091>.
- **Fresh data:** the database lives in memory, so `down` then `up` restores the starting data.
- **Keep it private.** Toolshop's [licence](https://github.com/testsmith-io/practice-software-testing/blob/main/LICENSE) allows private, non-commercial use only. The ports are bound to `127.0.0.1`; do not change that.
- **Browsers in containers:** the shop calls its API at `localhost:8091`. Run the browser container with `--network container:toolshop-preprod-gateway-1` so that address works.
- **Apple silicon and other Arm machines:** the Toolshop images are Intel/AMD only and run slowly under emulation.
