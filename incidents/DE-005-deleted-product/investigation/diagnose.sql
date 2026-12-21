SELECT product, max(revision) source_tip, arg_max(revision,arrival) last_applied,
arg_max(op,revision) source_action FROM changes JOIN live USING(product)
GROUP BY product HAVING max(revision)<>arg_max(revision,arrival);
