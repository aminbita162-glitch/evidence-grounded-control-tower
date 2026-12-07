---------------------------- MODULE isolation ----------------------------
(*
 * Formal isolation model for the Control Tower tenancy invariants
 * (Phase 34, task P34-T01).
 *
 * The module models the existing tenancy isolation of the evidence
 * ledger (kernel/ledger/chain.py) at the level of the invariants the
 * implementation already enforces:
 *
 *   1. Every ledger record is tagged with the tenant that owns the
 *      case chain it belongs to (TenantTagging).
 *   2. A read issued for a tenant returns only records tagged with
 *      that tenant; no action ever exposes a cross-tenant record
 *      (Isolation).
 *   3. A record is stored in at most one chain position (UniquePlacement).
 *   4. Appending extends the chain; no action rewrites or removes an
 *      existing record (Immutability).
 *
 * The model is a design aid for verification only. It is not executed
 * at runtime and it is not a production control.
 *)

EXTENDS Sequences, FiniteSets, TLC

CONSTANTS
    Tenants,        \* set of tenant identifiers
    Cases,          \* set of case identifiers
    RecordIds,      \* set of record identifiers
    RecordTenant    \* function: record id -> owning tenant

VARIABLE
    chains,         \* function: tenant -> (case -> sequence of record ids)
    views           \* function: tenant -> last read result (a set)

TypeOK ==
    /\ chains \in [Tenants -> [Cases -> Seq(RecordIds)]]
    /\ views \in [Tenants -> SUBSET RecordIds]

(* A stored record always belongs to the chain's own tenant. *)
TenantTagging ==
    \A t \in Tenants :
        \A c \in Cases :
            \A i \in 1..Len(chains[t][c]) :
                RecordTenant[chains[t][c][i]] = t

(* A record id is stored in at most one chain position. *)
UniquePlacement ==
    \A r \in RecordIds :
        Cardinality({<<t, c, i>> \in
                         {<<t, c, i>> \in Tenants \X Cases \X Int :
                             i >= 1 /\ i <= Len(chains[t][c])} :
                         chains[t][c][i] = r}) <= 1

(* No action ever exposes a record of another tenant. *)
Isolation ==
    \A t \in Tenants :
        views[t] \subseteq {r \in RecordIds : RecordTenant[r] = t}

Init ==
    /\ chains = [t \in Tenants |-> [c \in Cases |-> << >>]]
    /\ views = [t \in Tenants |-> {}]

AppendRecord(t, c, r) ==
    /\ t \in Tenants
    /\ c \in Cases
    /\ r \in RecordIds
    /\ RecordTenant[r] = t
    /\ chains' = [chains EXCEPT ![t][c] = Append(chains[t][c], r)]
    /\ views' = views

ReadTenant(t) ==
    /\ t \in Tenants
    /\ views' = [views EXCEPT ![t] =
         {r \in RecordIds : RecordTenant[r] = t}]
    /\ chains' = chains

Next ==
    \E t \in Tenants :
        \/ \E c \in Cases, r \in RecordIds : AppendRecord(t, c, r)
        \/ ReadTenant(t)

(* The invariant checked after every step. *)
Invariant ==
    /\ TypeOK
    /\ TenantTagging
    /\ UniquePlacement
    /\ Isolation

(* Append-only: chains only grow at the tail, never change history. *)
Immutability ==
    [][\A t \in Tenants :
        \A c \in Cases :
            \/ chains'[t][c] = chains[t][c]
            \/ \E r \in RecordIds :
                  chains'[t][c] = Append(chains[t][c], r)
    ]_<<chains>>

Spec == Init /\ [][Next]_<<chains, views>>

=============================================================================
\* Written by hand for the Control Tower. Verification aid only.
