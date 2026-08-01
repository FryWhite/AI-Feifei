# Quality gates

## Automated

1. Run the asset inspector and review action names, numeric order and dimensions.
2. Unit-test animation transitions, stream framing, reasoning/content extraction, error mapping, abort and stale-event rejection.
3. Test storage defaults, opt-in persistence and clearing.
4. Test the page contract: input, send, stop, settings guidance, optional reasoning UI and responsive landmarks.
5. Run language syntax/static checks and the complete test suite.
6. Run `validate_pet_project.py` and scan the complete repository for secrets.
7. Validate the deployment workflow and confirm it publishes the intended directory only.

## Manual

- Tap character while idle and while talking.
- Enter multi-line Chinese text with an IME.
- Rotate a real mobile device between portrait and landscape.
- Exercise a real streamed answer and stop it midway.
- Confirm stopped partial text stays visible but is absent from the next request context.
- Test missing key, invalid key, offline, timeout, rate limit and malformed response.
- Refresh: settings follow their configured persistence; conversation clears.
- Open the deployed URL, verify HTTP success and inspect browser console/network errors.

## Release evidence

Report exact commands, pass counts, live URL, commit and known limitations. Never claim CORS, deployment or secret safety solely from source inspection.
