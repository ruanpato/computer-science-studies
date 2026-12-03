// What the buttons of the animation do: a position that goes from 0, before any symbol, to the last step of the run, by
// hand or with a timer. It knows nothing of the page, and the tests give it a timer of their own.

export interface Clock {
  set(action: () => void, milliseconds: number): number;
  clear(timer: number): void;
}

export class Player {
  position = 0;
  /** The time between two steps, in milliseconds. */
  delay = 1000;
  private last = 0;
  private timer: number | null = null;

  constructor(
    private readonly clock: Clock,
    private readonly changed: () => void,
  ) {}

  get playing(): boolean {
    return this.timer !== null;
  }

  get atStart(): boolean {
    return this.position === 0;
  }

  get atEnd(): boolean {
    return this.position === this.last;
  }

  /** Starts over with a run that has so many steps after the first. */
  load(last: number): void {
    this.stop();
    this.last = last;
    this.position = 0;
    this.changed();
  }

  /** Plays to the end, from where the run is, or from the start when it is at the end. */
  play(): void {
    this.stop();
    if (this.atEnd) {
      this.position = 0;
    }
    this.wait();
    this.changed();
  }

  pause(): void {
    this.stop();
    this.changed();
  }

  /** Goes to a position by hand, which pauses. */
  goTo(position: number): void {
    this.stop();
    this.position = Math.max(0, Math.min(position, this.last));
    this.changed();
  }

  private wait(): void {
    if (!this.atEnd) {
      this.timer = this.clock.set(() => {
        this.timer = null;
        this.position += 1;
        this.wait();
        this.changed();
      }, this.delay);
    }
  }

  private stop(): void {
    if (this.timer !== null) {
      this.clock.clear(this.timer);
      this.timer = null;
    }
  }
}
