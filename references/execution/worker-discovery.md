# Discovery packet

Add findings: array of {id, type: code/description, location, scenario, impact, evidence}. These are candidates; priority, origin, blocking, title and correction are assessed after verification. Return this packet, not a canonical record/report.

Use the [common packet envelope](worker-packets.md) and role-qualified provisional finding IDs. Read changed hunks, affected symbols and required producer/consumer boundaries in bounded fragments. Expand to the next concrete dependency/unanswered requirement; inspect raw assigned code independently. Reuse neutral checks only for matching inputs/configuration. Stop once assigned flows/gates are covered and candidates have concrete triggers/consequences; return remaining material questions as limitations. Unsupported hypotheses stay outside findings. No delegation, product fixes or remote mutation.
