/- Acceptance module (statements). The axioms of EVERY theorem are printed and machine-checked by scripts/check.sh.
   Acceptance module: run with `lake env lean Acceptance.lean` after `lake build`. Prints the exact statements and the axioms. -/
import Phase30Formal

open Phase30

-- main theorems
#check @Phase30.T1M
#check @Phase30.T1M_small
#check @Phase30.T1M_core
#check @Phase30.T1M_small_entries
#check @Phase30.step_form
#check @Phase30.inclusion_exclusion
#check @Phase30.counterexample_q4
#check @Phase30.weight_total
#check @Phase30.threshold_zero
#check @Phase30.threshold_attained
-- Phase 30.22 (exact P0)
#check @Phase30.exact_P0_num
#check @Phase30.exact_P0_trunc
#check @Phase30.coef_spec
#check @Phase30.tcoef_eq
#check @Phase30.T1M_zero_iff
#check @Phase30.keys_total
#check @Phase30.P0num_le_total
#check @Phase30.P0_complement
#check @Phase30.allMasks_nodup
#check @Phase30.DFRnum_le
#check @Phase30.keys_length
#check @Phase30.keys_zero
#check @Phase30.denom_pos

#print axioms Phase30.T1M
#print axioms Phase30.T1M_small
#print axioms Phase30.T1M_core
#print axioms Phase30.T1M_small_entries
#print axioms Phase30.step_form
#print axioms Phase30.inclusion_exclusion
#print axioms Phase30.counterexample_q4
#print axioms Phase30.weight_total
#print axioms Phase30.dec0_region
#print axioms Phase30.dec1_region
#print axioms Phase30.window
#print axioms Phase30.two_L_sub_two
#print axioms Phase30.two_Lm_sub_two
#print axioms Phase30.f2_congr
#print axioms Phase30.cent_range
#print axioms Phase30.DFRnum_pos_iff
#print axioms Phase30.threshold_zero
#print axioms Phase30.threshold_attained
#print axioms Phase30.emod_cases
#print axioms Phase30.maskSum_congr
#print axioms Phase30.exists_full_mask
