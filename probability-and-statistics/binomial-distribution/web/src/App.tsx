import React from "react";
import logo from "./logo.svg";
import { createField, createForm, Field } from "mobx-easy-form";
import { Observer } from "mobx-react";
import { useMemo } from "react";
import "./App.css";

function App() {
  const { form, numberOfTrials, minimumNumberOfSuccessesDesired } =
    useMemo(() => {
      const form = createForm({
        onSubmit({ values }) {
          console.log("Values:", values);
        },
      });

      const numberOfTrials: Field<string, number | undefined> = createField({
        id: "numberOfTrials",
        form,
        initialValue: "10",
        validate(numberOfTrials) {
          if (numberOfTrials.length > 0) {
            return { error: undefined, parsed: Number(numberOfTrials) };
          }

          return {
            error: "Number of trials (n) is required",
            parsed: undefined,
          };
        },
      });

      const minimumNumberOfSuccessesDesired: Field<string, number | undefined> =
        createField({
          id: "minimumNumberOfSuccessesDesired",
          form,
          initialValue: "10",
          validate(minimumNumberOfSuccessesDesired) {
            if (minimumNumberOfSuccessesDesired.length > 0) {
              return {
                error: undefined,
                parsed: Number(minimumNumberOfSuccessesDesired),
              };
            }

            return {
              error: "Minimum number of successes desired (x1) is required",
              parsed: undefined,
            };
          },
        });

      const maximumNumberOfSuccessesDesired: Field<string, number | undefined> =
        createField({
          id: "maximumNumberOfSuccessesDesired",
          form,
          initialValue: "10",
          validate(
            maximumNumberOfSuccessesDesired,
            minimumNumberOfSuccessesDesired,
          ) {
            if (
              maximumNumberOfSuccessesDesired.length > 0 ||
              minimumNumberOfSuccessesDesired.length > 0
            ) {
              return {
                error: undefined,
                parsed: Number(maximumNumberOfSuccessesDesired),
              };
            }

            return {
              error: "Maximum number of successes desired (x2) is required",
              parsed: undefined,
            };
          },
        });

      return {
        form,
        numberOfTrials /* n */,
        minimumNumberOfSuccessesDesired /* x1 */,
        maximumNumberOfSuccessesDesired /* x2 */,
        probabilityOfGettingSuccessInOneTrial /* p */,
        //probabilityOfGettingAFailureInOneTrial, /* q = 1 - p */
      };
    }, []);

  return (
    <div className="App">
      <header className="App-header">
        <img src={logo} className="App-logo" alt="logo" />
        <p>
          Edit <code>src/App.tsx</code> and save to reload.
        </p>
        <a
          className="App-link"
          href="https://reactjs.org"
          target="_blank"
          rel="noopener noreferrer"
        >
          Learn React
        </a>
      </header>
    </div>
  );
}

export default App;
