import React from "react";
import { render, screen } from "@testing-library/react";
import App from "./App";

test("shows the title of the calculator", () => {
  render(<App />);
  expect(
    screen.getByRole("heading", { name: "Binomial distribution" }),
  ).toBeInTheDocument();
});
