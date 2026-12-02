-- The states of the two machines that listen for the secret knock 1101. Each state says how much of the
-- knock has been heard; only the Moore machine needs one for the whole knock.
package knock_states is
    type moore_state is (nothing, one_knock, two_knocks, rest, whole_knock);
    type mealy_state is (nothing, one_knock, two_knocks, rest);
end package knock_states;
