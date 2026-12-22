// Loaded before the service by the check, so that it can move the service's clock forward.
const RealDate = Date;
let offset = 0;

process.on("message", (message) => {
  offset = message.offset;
  process.send("moved");
});

globalThis.Date = class extends RealDate {
  constructor(...values) {
    super(...(values.length ? values : [RealDate.now() + offset]));
  }

  static now() {
    return RealDate.now() + offset;
  }
};
