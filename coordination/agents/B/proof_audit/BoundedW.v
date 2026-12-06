(** * BoundedW.v -- account B (WS-B5): the quadratic lower bound of Theorem W_N.

    Statement (THEOREM_W_BOUNDED.md, section 2).  For the rule language L = Sigma* x y Sigma*
    and caret insertion, R = rho(L) = Sigma* x ^* y Sigma* ([NoLeast.R]).  If a positive
    Boolean combination f of wildcard patterns ([NoLeast.pb]) agrees with R on every word of
    length at most N, and 2K + 3 <= N, then

        size f >= 2 + 3 + ... + (K + 2)   (= list_sum (seq 2 (K+1))).

    Key lemma ([f_gap]): if x ^k y satisfies f and no star-free segment of a pattern of f has
    length k + 2, then x ^k z ^k y satisfies f.

    Only the lower bound is mechanised here; the upper-bound construction U_N and the Boolean-
    closure result W(b') are paper proofs (THEOREM_W_BOUNDED.md).  Compiled as a single file
    against the theories of FROZEN_START with [coqc -R theories RuleProof]; no axioms are
    used (see the Print Assumptions output kept next to this file). *)

From Coq Require Import List Arith Lia.
From RuleProof Require Import Glob CaseFold NoLeast.
Import ListNotations.

Section BoundedW.

Variable C : Type.
Variables x y car z : C.
Hypothesis xy : x <> y.
Hypothesis xc : x <> car.
Hypothesis xz : x <> z.
Hypothesis yc : y <> car.
Hypothesis yz : y <> z.
Hypothesis zc : z <> car.

Notation pat := (pattern C).

(** ** Wildcard-pattern plumbing *)

Lemma star_split : forall (p : pat) (w : list C),
  gmatch (Star :: p) w <-> exists a b, w = a ++ b /\ gmatch p b.
Proof.
  intros p w. split.
  - induction w as [|c w IH]; intros H.
    + exists [], []. split; [reflexivity|]. apply gmatch_star_inv in H.
      destruct H as [H|[c [s [E _]]]]; [exact H|discriminate].
    + apply gmatch_star_inv in H. destruct H as [H|[c' [s [E H]]]].
      * exists [], (c :: w). split; [reflexivity|exact H].
      * injection E as -> ->. destruct (IH H) as [a [b [-> Hb]]].
        exists (c' :: a), b. split; [reflexivity|exact Hb].
  - intros [a [b [-> Hb]]]. induction a as [|c a IH]; simpl.
    + apply gm_star_nil. exact Hb.
    + apply gm_star_cons. exact IH.
Qed.

Lemma app_intro : forall (p q : pat) w1 w2,
  gmatch p w1 -> gmatch q w2 -> gmatch (p ++ q) (w1 ++ w2).
Proof.
  intros p q w1 w2 H1 H2. induction H1; simpl.
  - exact H2.
  - apply gm_lit. exact IHgmatch.
  - apply gm_one. exact IHgmatch.
  - apply gm_star_nil. exact IHgmatch.
  - apply gm_star_cons. exact IHgmatch.
Qed.

Lemma app_elim : forall (p q : pat) w,
  gmatch (p ++ q) w -> exists w1 w2, w = w1 ++ w2 /\ gmatch p w1 /\ gmatch q w2.
Proof.
  induction p as [|t p IH]; intros q w H; simpl in H.
  - exists [], w. split; [reflexivity|]. split; [constructor|exact H].
  - destruct t as [| |c].
    + apply star_split in H. destruct H as [a [b [-> Hb]]].
      destruct (IH q b Hb) as [b1 [b2 [-> [H1 H2]]]].
      exists (a ++ b1), b2. split; [rewrite app_assoc; reflexivity|]. split; [|exact H2].
      apply star_split. exists a, b1. split; [reflexivity|exact H1].
    + apply gmatch_one_inv in H. destruct H as [c [s [-> Hs]]].
      destruct (IH q s Hs) as [w1 [w2 [-> [H1 H2]]]].
      exists (c :: w1), w2. split; [reflexivity|]. split; [apply gm_one; exact H1|exact H2].
    + apply gmatch_lit_inv in H. destruct H as [s [-> Hs]].
      destruct (IH q s Hs) as [w1 [w2 [-> [H1 H2]]]].
      exists (c :: w1), w2. split; [reflexivity|]. split; [apply gm_lit; exact H1|exact H2].
Qed.

Definition nstar (t : tok C) : bool := match t with Star => false | _ => true end.

Lemma starfree_len : forall (s : pat) w, forallb nstar s = true -> gmatch s w ->
  length w = length s.
Proof.
  induction s as [|t s IH]; intros w Hs H.
  - apply gmatch_nil_inv in H. subst. reflexivity.
  - simpl in Hs. apply andb_prop in Hs. destruct Hs as [Ht Hs].
    destruct t as [| |c]; [discriminate| |].
    + apply gmatch_one_inv in H. destruct H as [c [w' [-> H]]]. simpl. f_equal. auto.
    + apply gmatch_lit_inv in H. destruct H as [w' [-> H]]. simpl. f_equal. auto.
Qed.

(** ** Segments: the maximal star-free factors of a pattern *)

Fixpoint segs (p : pat) : list pat :=
  match p with
  | [] => [[]]
  | Star :: q => [] :: segs q
  | t :: q => match segs q with
              | [] => [[t]]
              | s :: ss => (t :: s) :: ss
              end
  end.

Lemma segs_len : forall p : pat, list_sum (map (@length _) (segs p)) <= length p.
Proof.
  induction p as [|t p IH]; simpl; [lia|].
  destruct t as [| |c]; simpl.
  - lia.
  - destruct (segs p) as [|s ss]; simpl in *; lia.
  - destruct (segs p) as [|s ss]; simpl in *; lia.
Qed.

Lemma decomp : forall p : pat, exists s0 rest, p = s0 ++ rest /\ forallb nstar s0 = true /\
  (rest = [] \/ exists p', rest = Star :: p').
Proof.
  induction p as [|t p IH].
  - exists [], []. auto.
  - destruct t as [| |c].
    + exists [], (Star :: p). split; [reflexivity|]. split; [reflexivity|]. right. eauto.
    + destruct IH as [s0 [rest [-> [Hs Hr]]]]. exists (One :: s0), rest. auto.
    + destruct IH as [s0 [rest [-> [Hs Hr]]]]. exists (Lit c :: s0), rest. auto.
Qed.

Lemma segs_head : forall (s0 rest : pat), forallb nstar s0 = true ->
  (rest = [] \/ exists p', rest = Star :: p') -> exists ss, segs (s0 ++ rest) = s0 :: ss.
Proof.
  induction s0 as [|t s0 IH]; intros rest Hs Hr; simpl.
  - destruct Hr as [->|[p' ->]]; simpl; eauto.
  - simpl in Hs. apply andb_prop in Hs. destruct Hs as [Ht Hs].
    destruct (IH rest Hs Hr) as [ss Hss].
    destruct t as [| |c]; [discriminate| |]; rewrite Hss; eauto.
Qed.

(** ** A cut of the matched word that lies under a star *)

Definition spanned (p : pat) (u v : list C) : Prop :=
  exists p1 p2, p = p1 ++ Star :: p2 /\ gmatch (p1 ++ [Star]) u /\ gmatch (Star :: p2) v.

Lemma spanned_insert : forall p u v t, spanned p u v -> gmatch p (u ++ t ++ v).
Proof.
  intros p u v t [p1 [p2 [-> [Hu Hv]]]].
  apply app_elim in Hu. destruct Hu as [u1 [u2 [-> [H1 _]]]].
  apply star_split in Hv. destruct Hv as [a [b [-> Hb]]].
  replace ((u1 ++ u2) ++ t ++ a ++ b) with (u1 ++ ((u2 ++ t ++ a) ++ b))
    by (rewrite <- !app_assoc; reflexivity).
  apply app_intro; [exact H1|]. apply star_split. exists (u2 ++ t ++ a), b. auto.
Qed.

Lemma cut_or_seg : forall n (p : pat) w, length p <= n -> gmatch p w -> 2 <= length w ->
  (exists u v, w = u ++ v /\ 1 <= length u /\ 1 <= length v /\ spanned p u v)
  \/ In (length w) (map (@length _) (segs p)).
Proof.
  induction n as [|n IH]; intros p w Hn H Hw.
  - destruct p; [|simpl in Hn; lia]. apply gmatch_nil_inv in H. subst. simpl in Hw. lia.
  - destruct (decomp p) as [s0 [rest [Ep [Hs Hr]]]].
    destruct (segs_head s0 rest Hs Hr) as [ss Hss].
    assert (Hin : length s0 = length w -> In (length w) (map (@length _) (segs p))).
    { intros E. subst p. rewrite Hss. left. exact E. }
    destruct Hr as [->|[p' ->]].
    + rewrite app_nil_r in Ep. subst p. right. apply Hin.
      symmetry. apply starfree_len; assumption.
    + subst p. apply app_elim in H. destruct H as [w0 [w1 [-> [H0 H1]]]].
      pose proof (starfree_len s0 w0 Hs H0) as L0.
      rewrite app_length in Hw.
      destruct s0 as [|t0 s0'].
      * (* the pattern starts with a star *)
        simpl in L0. destruct w0; [|simpl in L0; discriminate]. simpl in *.
        apply star_split in H1. destruct H1 as [a [b [-> Hb]]].
        destruct a as [|c a'].
        -- simpl in *. destruct (IH p' b) as [[u [v [E [Lu [Lv Hsp]]]]]|Hseg];
             [simpl in Hn; lia|exact Hb|exact Hw| |].
           ++ left. exists u, v. split; [exact E|]. split; [exact Lu|]. split; [exact Lv|].
              destruct Hsp as [p1 [p2 [-> [Hu Hv]]]].
              exists (Star :: p1), p2. split; [reflexivity|]. split; [|exact Hv].
              simpl. apply gm_star_nil. exact Hu.
           ++ right. simpl. right. exact Hseg.
        -- left. exists [c], (a' ++ b). split; [reflexivity|].
           simpl in Hw. rewrite app_length in Hw. simpl. split; [lia|].
           split; [rewrite app_length; lia|].
           exists [], p'. split; [reflexivity|]. split.
           ++ simpl. apply gm_star_cons. apply gm_star_nil. constructor.
           ++ apply star_split. exists a', b. auto.
      * (* a non-empty star-free first segment *)
        destruct (Nat.eq_dec (length w1) 0) as [E1|E1].
        -- right. apply Hin. rewrite app_length. lia.
        -- left. exists w0, w1. split; [reflexivity|]. rewrite L0. simpl.
           split; [lia|]. split; [lia|].
           exists (t0 :: s0'), p'. split; [reflexivity|]. split; [|exact H1].
           rewrite <- (app_nil_r w0). apply app_intro; [exact H0|]. apply gm_star_nil. constructor.
Qed.

(** ** The words x ^k y and x ^k z ^k y *)

Definition wk (k : nat) : list C := x :: repeat car k ++ [y].
Definition wk' (k : nat) : list C := x :: repeat car k ++ z :: repeat car k ++ [y].

Lemma repeat_split : forall k t (u v : list C), u ++ v = repeat car k ++ [y] ->
  length u = t -> t <= k -> u = repeat car t /\ v = repeat car (k - t) ++ [y].
Proof.
  intros k t. revert k. induction t as [|t IH]; intros k u v E Lu Ht.
  - destruct u; [|discriminate]. simpl in *. rewrite Nat.sub_0_r. auto.
  - destruct u as [|c u]; [discriminate|]. destruct k as [|k]; [lia|].
    simpl in E, Lu. injection E as -> E. injection Lu as Lu.
    destruct (IH k u v E Lu ltac:(lia)) as [-> ->]. auto.
Qed.

Lemma pat_gap : forall (p : pat) k, gmatch p (wk k) ->
  ~ In (k + 2) (map (@length _) (segs p)) -> gmatch p (wk' k).
Proof.
  intros p k H Hns.
  assert (Lw : length (wk k) = k + 2) by (unfold wk; simpl; rewrite app_length, repeat_length; simpl; lia).
  destruct (cut_or_seg (length p) p (wk k) (le_n _) H ltac:(lia))
    as [[u [v [E [Lu [Lv Hsp]]]]]|Hseg]; [|rewrite Lw in Hseg; contradiction].
  destruct u as [|c u']; [simpl in Lu; lia|].
  unfold wk in E. simpl in E. injection E as <- E.
  assert (Lt : length u' <= k).
  { assert (length (u' ++ v) = length (repeat car k ++ [y])) by (rewrite E; reflexivity).
    rewrite !app_length, repeat_length in H0. simpl in H0. lia. }
  destruct (repeat_split k (length u') u' v (eq_sym E) eq_refl Lt) as [Eu Ev].
  set (t := length u') in *.
  pose proof (spanned_insert p (x :: u') v (repeat car (k - t) ++ z :: repeat car t) Hsp) as G.
  replace (wk' k) with ((x :: u') ++ (repeat car (k - t) ++ z :: repeat car t) ++ v); [exact G|].
  rewrite Eu, Ev. unfold wk'. simpl. f_equal.
  replace (repeat car k) with (repeat car t ++ repeat car (k - t))
    by (rewrite <- repeat_app; f_equal; lia).
  repeat rewrite <- app_assoc. simpl. repeat rewrite <- app_assoc. reflexivity.
Qed.

(** ** Formulas *)

Fixpoint seglens (f : pb C) : list nat :=
  match f with
  | PTrue _ | PFalse _ => []
  | PAt _ p => map (@length _) (segs p)
  | PAnd _ a b | POr _ a b => seglens a ++ seglens b
  end.

Lemma seglens_size : forall f, list_sum (seglens f) <= size C f.
Proof.
  induction f as [| |p|a IHa b IHb|a IHa b IHb]; simpl; try lia.
  - apply segs_len.
  - rewrite list_sum_app. lia.
  - rewrite list_sum_app. lia.
Qed.

Lemma f_gap : forall f k, psem C f (wk k) -> ~ In (k + 2) (seglens f) -> psem C f (wk' k).
Proof.
  induction f as [| |p|a IHa b IHb|a IHa b IHb]; intros k H Hn; simpl in *.
  - exact I.
  - exact H.
  - apply pat_gap; assumption.
  - destruct H as [Ha Hb]. split; [apply IHa|apply IHb]; auto;
      intros Hi; apply Hn; apply in_or_app; auto.
  - destruct H as [Ha|Hb]; [left; apply IHa|right; apply IHb]; auto;
      intros Hi; apply Hn; apply in_or_app; auto.
Qed.

(** ** Membership of the two words in R = rho(L) *)

Lemma R_wk : forall k, R C x y car (wk k).
Proof. intros k. exists [], [], k. reflexivity. Qed.

Lemma rev_repeat' : forall (a : C) n, rev (repeat a n) = repeat a n.
Proof.
  intros a n. induction n as [|n IH]; [reflexivity|].
  simpl. rewrite IH. change [a] with (repeat a 1). rewrite <- repeat_app.
  rewrite Nat.add_comm. reflexivity.
Qed.

Lemma repeat_head : forall a a' b c (l l' : list C), b <> car -> c <> car ->
  repeat car a ++ b :: l = repeat car a' ++ c :: l' -> b = c.
Proof.
  induction a as [|a IH]; intros a' b c l l' Hb Hc E; destruct a' as [|a']; simpl in E.
  - injection E as E _. exact E.
  - injection E as E _. exfalso. apply Hb. exact E.
  - injection E as E _. exfalso. apply Hc. symmetry. exact E.
  - injection E as E. exact (IH a' b c l l' Hb Hc E).
Qed.

Lemma not_R_wk' : forall k, ~ R C x y car (wk' k).
Proof.
  intros k [u [v [n E]]]. unfold wk' in E.
  destruct v as [|d v'].
  - (* v = [] *)
    replace (x :: repeat car k ++ z :: repeat car k ++ [y])
      with ((x :: repeat car k ++ z :: repeat car k) ++ [y]) in E
      by (simpl; rewrite <- !app_assoc; reflexivity).
    replace (u ++ x :: repeat car n ++ [y]) with ((u ++ x :: repeat car n) ++ [y]) in E
      by (rewrite <- !app_assoc; reflexivity).
    apply app_inj_tail in E. destruct E as [E _].
    apply (f_equal (@rev C)) in E. simpl in E.
    rewrite rev_app_distr in E. simpl in E. rewrite rev_repeat' in E.
    rewrite rev_app_distr in E. simpl in E. rewrite rev_repeat' in E.
    rewrite <- !app_assoc in E. simpl in E.
    (* E : repeat car k ++ z :: repeat car k ++ [x] = repeat car n ++ x :: rev u *)
    pose proof (repeat_head k n z x _ _ zc xc E) as Hzx. apply xz. symmetry. exact Hzx.
  - (* v non-empty: then y would occur twice, but wk' has one y *)
    exfalso.
    assert (Hne : d :: v' <> []) by discriminate.
    destruct (@exists_last C (d :: v') Hne) as [mid [e Emid]].
    rewrite Emid in E.
    replace (u ++ x :: repeat car n ++ y :: mid ++ [e])
      with ((u ++ x :: repeat car n ++ y :: mid) ++ [e]) in E
      by (simpl; repeat (rewrite <- app_assoc; simpl); reflexivity).
    replace (x :: repeat car k ++ z :: repeat car k ++ [y])
      with ((x :: repeat car k ++ z :: repeat car k) ++ [y]) in E
      by (simpl; repeat (rewrite <- app_assoc; simpl); reflexivity).
    apply app_inj_tail in E. destruct E as [E _].
    assert (Hin : In y (x :: repeat car k ++ z :: repeat car k)).
    { rewrite E. apply in_or_app. right. right. apply in_or_app. right. left. reflexivity. }
    simpl in Hin. destruct Hin as [Hin|Hin]; [apply xy; exact Hin|].
    apply in_app_or in Hin. destruct Hin as [Hin|Hin].
    + apply repeat_spec in Hin. apply yc. exact Hin.
    + simpl in Hin. destruct Hin as [Hin|Hin]; [apply yz; symmetry; exact Hin|].
      apply repeat_spec in Hin. apply yc. exact Hin.
Qed.

(** ** The lower bound *)

Lemma sum_incl : forall (S L : list nat), NoDup S -> incl S L -> list_sum S <= list_sum L.
Proof.
  induction S as [|a S IH]; intros L Hd Hi; simpl; [lia|].
  inversion Hd as [|a' S' Ha Hd']; subst.
  assert (HaL : In a L) by (apply Hi; left; reflexivity).
  apply in_split in HaL. destruct HaL as [L1 [L2 ->]].
  assert (Hs : list_sum S <= list_sum (L1 ++ L2)).
  { apply IH; [exact Hd'|]. intros b Hb.
    assert (In b (L1 ++ a :: L2)) by (apply Hi; right; exact Hb).
    apply in_app_or in H. apply in_or_app. destruct H as [H|[H|H]]; auto.
    subst. contradiction. }
  rewrite list_sum_app in *. simpl. lia.
Qed.

(** The bound needs only the two families of words: x ^k y in the language and x ^k z ^k y
    outside it, for every k <= K. *)
Lemma lb_core : forall (g : pb C) (K : nat),
  (forall k, k <= K -> psem C g (wk k)) ->
  (forall k, k <= K -> ~ psem C g (wk' k)) ->
  list_sum (seq 2 (S K)) <= size C g.
Proof.
  intros g K Hin Hout.
  assert (Hneed : forall k, k <= K -> In (k + 2) (seglens g)).
  { intros k Hk.
    destruct (in_dec Nat.eq_dec (k + 2) (seglens g)) as [Hi|Hn]; [exact Hi|exfalso].
    exact (Hout k Hk (f_gap g k (Hin k Hk) Hn)). }
  eapply Nat.le_trans; [|apply seglens_size].
  apply sum_incl; [apply seq_NoDup|].
  intros j Hj. apply in_seq in Hj.
  replace j with ((j - 2) + 2) by lia. apply Hneed. lia.
Qed.

Lemma len_wk : forall k, length (wk k) = k + 2.
Proof. intros k. unfold wk. simpl. rewrite app_length, repeat_length. simpl. lia. Qed.

Lemma len_wk' : forall k, length (wk' k) = 2 * k + 3.
Proof.
  intros k. unfold wk'. simpl. rewrite app_length, repeat_length. simpl.
  rewrite app_length, repeat_length. simpl. lia.
Qed.

Theorem bounded_lower_bound : forall (f : pb C) (N K : nat),
  (forall w, length w <= N -> (psem C f w <-> R C x y car w)) ->
  2 * K + 3 <= N ->
  list_sum (seq 2 (S K)) <= size C f.
Proof.
  intros f N K Hagree HK. apply lb_core.
  - intros k Hk. apply Hagree; [rewrite len_wk; lia|apply R_wk].
  - intros k Hk Hw. apply (not_R_wk' k). apply Hagree; [rewrite len_wk'; lia|exact Hw].
Qed.

(** ** Sigma's default case-insensitive matching (NoLeast.v section "case-insensitive")

    Patterns are matched through a per-code-point fold [fold] that fixes x, y, ^ and z.  The
    case-insensitive rule language's least repair is [Rci] = {w | fold w in R}; [psemi] is the
    case-insensitive semantics of a formula.  The same bound holds. *)

Section CI.
Variable fold : C -> C.
Hypothesis fx : fold x = x.
Hypothesis fy : fold y = y.
Hypothesis fc : fold car = car.
Hypothesis fz : fold z = z.

Lemma fold_repeat : forall n, fold_str C fold (repeat car n) = repeat car n.
Proof. induction n as [|n IH]; [reflexivity|]. unfold fold_str in *. simpl. rewrite fc, IH. reflexivity. Qed.

Lemma fold_wk : forall k, fold_str C fold (wk k) = wk k.
Proof.
  intros k. unfold wk, fold_str. simpl. rewrite fx, map_app.
  change (map fold (repeat car k)) with (fold_str C fold (repeat car k)). rewrite fold_repeat.
  simpl. rewrite fy. reflexivity.
Qed.

Lemma fold_wk' : forall k, fold_str C fold (wk' k) = wk' k.
Proof.
  intros k. unfold wk', fold_str. simpl. rewrite fx, map_app.
  change (map fold (repeat car k)) with (fold_str C fold (repeat car k)). rewrite fold_repeat.
  simpl. rewrite fz, map_app.
  change (map fold (repeat car k)) with (fold_str C fold (repeat car k)). rewrite fold_repeat.
  simpl. rewrite fy. reflexivity.
Qed.

Theorem bounded_lower_bound_ci : forall (f : pb C) (N K : nat),
  (forall w, length w <= N -> (psemi C fold f w <-> Rci C x y car fold w)) ->
  2 * K + 3 <= N ->
  list_sum (seq 2 (S K)) <= size C f.
Proof.
  intros f N K Hagree HK. rewrite <- (size_foldf C fold f). apply lb_core.
  - intros k Hk. rewrite <- fold_wk. apply psemi_iff.
    apply Hagree; [rewrite len_wk; lia|]. unfold Rci. rewrite fold_wk. apply R_wk.
  - intros k Hk Hw. rewrite <- fold_wk' in Hw. apply psemi_iff in Hw.
    apply (not_R_wk' k). rewrite <- fold_wk'.
    apply Hagree; [rewrite len_wk'; lia|exact Hw].
Qed.
End CI.

(** The sum in closed form: 2 * (2 + ... + (K+2)) = (K+1)(K+4). *)
Lemma sum_seq2 : forall K, 2 * list_sum (seq 2 K) = K * (K + 3).
Proof.
  induction K as [|K IH]; [reflexivity|].
  rewrite seq_S, list_sum_app. simpl. nia.
Qed.

Lemma sum_seq_closed : forall K, 2 * list_sum (seq 2 (S K)) = (S K) * (K + 4).
Proof. intros K. rewrite sum_seq2. nia. Qed.

End BoundedW.

Print Assumptions bounded_lower_bound.
Print Assumptions sum_seq_closed.
Print Assumptions bounded_lower_bound_ci.
