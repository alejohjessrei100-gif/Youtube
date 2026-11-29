import { FEEDER_EVENTS, feederSteps } from "../../src/feeder/shots";
import { SECONDS } from "../../src/feeder/words";
console.log(JSON.stringify({ ...FEEDER_EVENTS(), steps: feederSteps(), total: SECONDS }));
