const SEND_INTERVAL_MS = 150;

export class DataSender {
  constructor(serverUrl) {
    this.serverUrl = serverUrl;
    this.lastSentTime = 0;
    this.inflight = false;
    this.controller = null;
  }

  send(results) {
    if (this.inflight || !results.hasChanges) return;

    const now = performance.now();
    if (now - this.lastSentTime < SEND_INTERVAL_MS) return;

    const body = this.preparePayload(results);
    if (Object.keys(body).length === 0) return;

    this.inflight = true;
    this.lastSentTime = now;

    // Cancel previous request if still pending
    if (this.controller) {
      this.controller.abort();
    }

    this.controller = new AbortController();

    fetch(this.serverUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: this.controller.signal
    })
      .then((r) => r.json())
      .then((data) => {
        this.logResults(data);
      })
      .catch((error) => {
        if (error.name !== 'AbortError') {
          console.error("classify error:", error);
        }
      })
      .finally(() => {
        this.inflight = false;
      });
  }

  preparePayload(results) {
    const body = {};

    if (results.face?.changed) {
      body.face = results.face.vector;
    }

    if (results.pose?.changed) {
      body.pose = results.pose.vector;
    }

    if (results.hands?.left?.changed) {
      body.left_hand = results.hands.left.vector;
    }

    if (results.hands?.right?.changed) {
      body.right_hand = results.hands.right.vector;
    }

    return body;
  }

  logResults(data) {
    const logs = [];
    
    if (data.face) {
      // Ako je data.face objekat, prikaži njegove ključeve ili stringifikuj
      if (typeof data.face === 'object' && data.face !== null) {
        if (data.face.label || data.face.category) {
          logs.push(`FACE ▶ ${data.face.label || data.face.category}`);
        } else if (data.face.classification) {
          logs.push(`FACE ▶ ${data.face.classification}`);
        } else {
          // Prikaži ključeve objekta
          logs.push(`FACE ▶ ${Object.keys(data.face).join(', ')}`);
        }
      } else {
        logs.push(`FACE ▶ ${data.face}`);
      }
    }

    if (data.pose) {
      if (typeof data.pose === 'object' && data.pose !== null) {
        if (data.pose.label || data.pose.category) {
          logs.push(`POSE ▶ ${data.pose.label || data.pose.category}`);
        } else if (data.pose.classification) {
          logs.push(`POSE ▶ ${data.pose.classification}`);
        } else {
          logs.push(`POSE ▶ ${Object.keys(data.pose).join(', ')}`);
        }
      } else {
        logs.push(`POSE ▶ ${data.pose}`);
      }
    }

    if (data.left_hand) {
      if (typeof data.left_hand === 'object' && data.left_hand !== null) {
        if (data.left_hand.label || data.left_hand.category) {
          logs.push(`L-HAND ▶ ${data.left_hand.label || data.left_hand.category}`);
        } else if (data.left_hand.classification) {
          logs.push(`L-HAND ▶ ${data.left_hand.classification}`);
        } else {
          logs.push(`L-HAND ▶ ${Object.keys(data.left_hand).join(', ')}`);
        }
      } else {
        logs.push(`L-HAND ▶ ${data.left_hand}`);
      }
    }

    if (data.right_hand) {
      if (typeof data.right_hand === 'object' && data.right_hand !== null) {
        if (data.right_hand.label || data.right_hand.category) {
          logs.push(`R-HAND ▶ ${data.right_hand.label || data.right_hand.category}`);
        } else if (data.right_hand.classification) {
          logs.push(`R-HAND ▶ ${data.right_hand.classification}`);
        } else {
          logs.push(`R-HAND ▶ ${Object.keys(data.right_hand).join(', ')}`);
        }
      } else {
        logs.push(`R-HAND ▶ ${data.right_hand}`);
      }
    }

    if (logs.length > 0) {
      console.log("Detection results:", logs.join(' | '));
    }
  }
}