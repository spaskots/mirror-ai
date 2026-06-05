// detection/DataSender.js
const SEND_INTERVAL_MS = 150;
const MAX_BUFFER = 512 * 1024; // 512KB

// izvlači “label” iz objekta koji dolazi sa servera
function extractLabel(obj) {
  if (typeof obj !== "object" || obj === null) {
    return obj != null ? String(obj) : null;
  }
  if (obj.label) return String(obj.label);
  if (obj.category) return String(obj.category);
  if (obj.classification) return String(obj.classification);
  return Object.keys(obj).join(", ");
}

export class DataSender {
  /**
   * @param {string} wsUrl
   * @param {object} [options]
   * @param {string} [options.subject] - koga posmatramo (npr. "Uroš", "RemoteUser-1")
   * @param {(payload: { subject: string, segments: any }) => void} [options.onSegmentsUpdate]
   *        - callback kad se segmenti promene (nije obavezno)
   */
  constructor(wsUrl, options = {}) {
    this.wsUrl = wsUrl;
    this.ws = null;

    this.subject = options.subject || "Unknown";
    this.onSegmentsUpdate = options.onSegmentsUpdate || null;

    this.lastSentTime = 0;

    // svi završeni segmenti po kanalu
    // [{ label, start, end }, ...]
    this.segments = {
      face: [],
      pose: [],
      leftHand: [],
      rightHand: [],
      gaze: [],
    };

    // trenutno otvoreni segment po kanalu
    // { label, start } ili null
    this.current = {
      face: null,
      pose: null,
      leftHand: null,
      rightHand: null,
      gaze: null,
    };

    this.connect();
  }

  connect() {
    this.ws = new WebSocket(this.wsUrl);

    this.ws.onopen = () => {
      console.log("Body WS connected");
    };

    this.ws.onclose = () => {
      console.log("Body WS closed, reconnecting...");
      setTimeout(() => this.connect(), 1000);
    };

    this.ws.onerror = (err) => {
      console.error("Body WS error:", err);
    };

    this.ws.onmessage = (ev) => {
      try {
        const data = JSON.parse(ev.data);
        this.handleServerResults(data);
      } catch {
        // ignore malformed
      }
    };
  }

  /**
   * Slanje vektora na backend – isto kao i ranije.
   */
  send(results) {
    if (!results.hasChanges) return;
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) return;

    const now = performance.now();
    if (now - this.lastSentTime < SEND_INTERVAL_MS) return;

    // backpressure guard
    if (this.ws.bufferedAmount > MAX_BUFFER) return;

    const body = this.preparePayload(results);
    if (Object.keys(body).length === 0) return;

    this.lastSentTime = now;
    this.ws.send(JSON.stringify(body));
  }

  preparePayload(results) {
    const body = {};

    if (results.face?.changed) body.face = results.face.vector;
    if (results.pose?.changed) body.pose = results.pose.vector;
    if (results.hands?.left?.changed) body.left_hand = results.hands.left.vector;
    if (results.hands?.right?.changed) body.right_hand = results.hands.right.vector;

    return body;
  }

  /**
   * Ovde dolaze već klasifikovani podaci sa servera (face/pose/hands…)
   * I ovde pravimo segmente sa { label, start, end } za sva 4 kanala.
   */
  handleServerResults(data) {
    const now = Date.now();

    const faceLabel = data.face ? extractLabel(data.face) : null;
    const poseLabel = data.pose ? extractLabel(data.pose) : null;
    const leftLabel = data.left_hand ? extractLabel(data.left_hand) : null;
    const rightLabel = data.right_hand ? extractLabel(data.right_hand) : null;

    this._updateChannelSegment("face", faceLabel, now);
    this._updateChannelSegment("pose", poseLabel, now);
    this._updateChannelSegment("leftHand", leftLabel, now);
    this._updateChannelSegment("rightHand", rightLabel, now);

    if (this.onSegmentsUpdate) {
      this.onSegmentsUpdate({
        subject: this.subject,
        segments: this.getSegments(),
      });
    }
  }

  /**
   * Logika za jedan kanal:
   * - ako nema current i dođe label -> otvori segment
   * - ako ima current i label je isti -> segment traje (ništa)
   * - ako ima current i label je drugi ili null -> zatvori stari (end = now),
   *   pa (ako je novi label != null) otvori novi.
   */
  _updateChannelSegment(channelKey, newLabel, timestamp) {
    const current = this.current[channelKey];
    const segList = this.segments[channelKey];

    // ako nema ni trenutnog ni novog labela -> nema ničega
    if (!current && (newLabel == null || newLabel === "")) return;

    if (current) {
      // isti label -> segment traje
      if (current.label === newLabel) return;

      // label se promenio ili nestao -> zatvori stari
      const closedSegment = {
        label: current.label,
        start: current.start,
        end: timestamp,
      };
      segList.push(closedSegment);
      console.log(
        `[BODY SEGMENT CLOSED][${this.subject}][${channelKey}]`,
        closedSegment
      );

      // ako novog labela nema -> nema novog segmenta
      if (newLabel == null || newLabel === "") {
        this.current[channelKey] = null;
        return;
      }

      // otvori novi segment
      const newSeg = {
        label: newLabel,
        start: timestamp,
      };
      this.current[channelKey] = newSeg;
      console.log(
        `[BODY SEGMENT OPENED][${this.subject}][${channelKey}]`,
        newSeg
      );
      return;
    }
    

    // ako nije postojao current, a dobili smo novi label -> prvi segment
    if (newLabel != null && newLabel !== "") {
      const newSeg = {
        label: newLabel,
        start: timestamp,
      };
      this.current[channelKey] = newSeg;
      console.log(
        `[BODY SEGMENT OPENED][${this.subject}][${channelKey}]`,
        newSeg
      );
    }
  }

  updateGazeLabel(label, timestamp = Date.now()) {
    this._updateChannelSegment("gaze", label, timestamp);

    if (this.onSegmentsUpdate) {
      this.onSegmentsUpdate({
        subject: this.subject,
        segments: this.getSegments(),
      });
    }
  }


  /**
   * Pozovi na kraju (unmount / kraj sobe) da zatvoriš sve otvorene segmente.
   */
  finalizeAll(timestamp = Date.now()) {
    ["face", "pose", "leftHand", "rightHand", "gaze"].forEach((ch) => {
      const cur = this.current[ch];
      if (cur) {
        const seg = {
          label: cur.label,
          start: cur.start,
          end: timestamp,
        };
        this.segments[ch].push(seg);
        console.log(
          `[BODY SEGMENT FINALIZED][${this.subject}][${ch}]`,
          seg
        );
        this.current[ch] = null;
      }
    });

    if (this.onSegmentsUpdate) {
      this.onSegmentsUpdate({
        subject: this.subject,
        segments: this.getSegments(),
      });
    }
  }

  /**
   * Getter za segmente (kopije nizova da ne dirneš state izvan klase).
   */
  getSegments() {
    return {
      face: [...this.segments.face],
      pose: [...this.segments.pose],
      leftHand: [...this.segments.leftHand],
      rightHand: [...this.segments.rightHand],
      gaze: [...this.segments.gaze],
    };
  }
}
