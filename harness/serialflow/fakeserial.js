(() => {
  window.__fw = window.__fw || 'new';   // 'new' => "512,1", 'old' => "!"
  window.__opens = 0; window.__sent = 0; window.__touch = false;
  class FakePort {
    constructor() { this.readable = null; this._t = null; }
    getInfo() { return { usbVendorId: 0x1a86, usbProductId: 0x7523 }; }
    async open() {
      if (this.readable) throw new DOMException('The port is already open.', 'InvalidStateError');
      window.__opens++;
      const mute = (window.__muteOpens || 0) > 0;
      if (mute) window.__muteOpens--;
      const enc = new TextEncoder(); let n = 0; const self = this;
      const make = (glitch) => new ReadableStream({
        start(ctrl) {
          self._t = setInterval(() => {
            if (mute) return;   // a board that came up without talking
            let s = '';
            for (let i = 0; i < 5; i++) {
              n++;
              window.__sent++;
              const v = 400 + Math.round(200 * Math.random());
              s += window.__fw === 'old' ? (window.__touch ? `${v}\n` : '!\n') : `${v},${window.__touch ? 0 : 1}\n`;
            }
            try { ctrl.enqueue(enc.encode(s)); } catch {}
          }, 40);
          if (glitch) setTimeout(() => {
            clearInterval(self._t);
            window.__glitches = (window.__glitches || 0) + 1;
            self.readable = make(false);
            ctrl.error(new DOMException('Framing error', 'FramingError'));
          }, 400);
        },
        cancel() { clearInterval(self._t); },
      });
      this.readable = make(!!window.__glitch);
    }
    async close() {
      clearInterval(this._t);
      if (!this.readable) throw new DOMException('The port is already closed.', 'InvalidStateError');
      if (this.readable.locked) throw new TypeError('Cannot close: readable locked');
      this.readable = null;
    }
  }
  const port = new FakePort(); let granted = [];
  Object.defineProperty(navigator, 'serial', { configurable: true, value: {
    requestPort: async () => { granted = [port]; return port; },
    getPorts: async () => granted,
    addEventListener() {}, removeEventListener() {},
  }});
})();
