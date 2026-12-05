(** * NoLeast.v -- Theorem W (RULEPROOF INFINITY): Sigma's positive wildcard fragment has no
    least, and no minimal, robust repair of [CommandLine|contains 'xy'] against caret
    insertion.

    Setting.
    - [W+]: positive Boolean combinations ([pb]) of wildcard-pattern languages ([gmatch] of
      Glob.v: '*' any string, '?' one character, literals).  This is what one Sigma field can
      express without [|re] and without negated atoms.
    - [ins u v]: v is u with any number of carets inserted anywhere (the CharacterInsertion
      modifier with the character set {^}).
    - [Lc]: the words containing the factor x y (the rule's language).
    - a robust repair of [Lc] is a language [S] with [Lc ⊆ S] that is closed under [ins].

    Results.
    - [rho_eq], [R_least]: rho(Lc) = Lc ∪ ins(Lc) is R = { u x ^n y v }, and R is the least
      robust repair (part (a) of Theorem W).
    - [W_overshoots]: every W+ language containing R contains a word outside R.
    - [R_not_W]: R is not in W+ (part (b)).
    - [no_least_W], [no_minimal_W]: no robust repair in W+ is least, or even minimal (parts (c)
      and (d)).

    Closed under the global context (see Print Assumptions at the end): no axioms. *)

From Coq Require Import List Arith Lia.
From RuleProof Require Import Glob.
Import ListNotations.

Section NoLeast.

Variable C : Type.
Variables x y car z : C.
Hypothesis xy : x <> y.
Hypothesis xc : x <> car.
Hypothesis xz : x <> z.
Hypothesis yc : y <> car.
Hypothesis yz : y <> z.
Hypothesis zc : z <> car.

(** ** Positive Boolean combinations of wildcard patterns *)

Inductive pb : Type :=
| PTrue | PFalse
| PAt (p : pattern C)
| PAnd (a b : pb)
| POr (a b : pb).

Fixpoint psem (f : pb) (w : list C) : Prop :=
  match f with
  | PTrue => True
  | PFalse => False
  | PAt p => gmatch p w
  | PAnd a b => psem a w /\ psem b w
  | POr a b => psem a w \/ psem b w
  end.

Fixpoint size (f : pb) : nat :=
  match f with
  | PTrue | PFalse => 0
  | PAt p => length p
  | PAnd a b | POr a b => size a + size b
  end.

(** ** Free positions *)

Fixpoint upd (w : list C) (i : nat) (c : C) : list C :=
  match w, i with
  | [], _ => []
  | _ :: w', 0 => c :: w'
  | a :: w', S j => a :: upd w' j c
  end.

(** In a match of [p] against [w], at most [length p] positions are matched by a literal or
    '?'; every other position lies under a '*' and may be replaced by any character. *)
Lemma gmatch_free : forall p w, gmatch p w ->
  exists F : list nat, length F <= length p /\
    forall i c, ~ In i F -> gmatch p (upd w i c).
Proof.
  intros p w H. induction H as [|c p s H [F [HF Hu]]|c p s H [F [HF Hu]]
                              |p s H [F [HF Hu]]|c p s H [F [HF Hu]]].
  - exists []. split; [auto|]. intros i c _. destruct i; constructor.
  - exists (0 :: map S F). split; [simpl; rewrite map_length; lia|].
    intros [|j] d Hi; [exfalso; apply Hi; left; reflexivity|].
    simpl. constructor. apply Hu. intros Hj. apply Hi. right. apply in_map. exact Hj.
  - exists (0 :: map S F). split; [simpl; rewrite map_length; lia|].
    intros [|j] d Hi; [exfalso; apply Hi; left; reflexivity|].
    simpl. constructor. apply Hu. intros Hj. apply Hi. right. apply in_map. exact Hj.
  - exists F. split; [simpl; lia|]. intros i d Hi. apply gm_star_nil. apply Hu. exact Hi.
  - exists (map S F). split; [rewrite map_length; exact HF|].
    intros [|j] d Hi; simpl.
    + apply gm_star_cons. exact H.
    + apply gm_star_cons. apply Hu. intros Hj. apply Hi. apply in_map. exact Hj.
Qed.

Lemma pb_free : forall f w, psem f w ->
  exists F : list nat, length F <= size f /\
    forall i c, ~ In i F -> psem f (upd w i c).
Proof.
  induction f as [| |p|a IHa b IHb|a IHa b IHb]; intros w H; simpl in *.
  - exists []. split; auto.
  - contradiction.
  - apply gmatch_free. exact H.
  - destruct H as [Ha Hb]. destruct (IHa w Ha) as [Fa [Ha1 Ha2]].
    destruct (IHb w Hb) as [Fb [Hb1 Hb2]]. exists (Fa ++ Fb). split.
    + rewrite app_length. lia.
    + intros i c Hi. split; [apply Ha2|apply Hb2]; intros Hj; apply Hi; apply in_or_app; auto.
  - destruct H as [H|H].
    + destruct (IHa w H) as [F [H1 H2]]. exists F. split; [lia|]. intros i c Hi. left. auto.
    + destruct (IHb w H) as [F [H1 H2]]. exists F. split; [lia|]. intros i c Hi. right. auto.
Qed.

(** Pigeonhole: a list of fewer than [n] numbers misses some [S j] with [j < n]. *)
Lemma all_or_miss : forall n (F : list nat),
  {j | j < n /\ ~ In j F} + {forall j, j < n -> In j F}.
Proof.
  induction n as [|n IH]; intros F.
  - right. intros j Hj. lia.
  - destruct (IH F) as [[j [Hj Hn]]|Hall].
    + left. exists j. split; [lia|exact Hn].
    + destruct (in_dec Nat.eq_dec n F) as [Hin|Hout].
      * right. intros j Hj. destruct (Nat.eq_dec j n) as [->|Hne]; [exact Hin|apply Hall; lia].
      * left. exists n. split; [lia|exact Hout].
Qed.

Lemma pigeon : forall n (F : list nat), length F < n -> exists j, j < n /\ ~ In (S j) F.
Proof.
  intros n F Hlen. destruct (all_or_miss n (map pred F)) as [[j [Hj Hn]]|Hall].
  - exists j. split; [exact Hj|]. intros H. apply Hn. change j with (pred (S j)). apply in_map. exact H.
  - exfalso. assert (Hle : length (seq 0 n) <= length (map pred F)).
    { apply NoDup_incl_length; [apply seq_NoDup|]. intros j Hj. apply in_seq in Hj. apply Hall. lia. }
    rewrite seq_length, map_length in Hle. lia.
Qed.

(** ** The languages *)

Inductive ins : list C -> list C -> Prop :=
| ins_nil : ins [] []
| ins_keep : forall a u v, ins u v -> ins (a :: u) (a :: v)
| ins_car : forall u v, ins u v -> ins u (car :: v).

Definition Lc (w : list C) : Prop := exists u v, w = u ++ x :: y :: v.
Definition R (w : list C) : Prop := exists u v n, w = u ++ x :: repeat car n ++ y :: v.
Definition robust (S : list C -> Prop) : Prop := forall u v, S u -> ins u v -> S v.
Definition repair (S : list C -> Prop) : Prop := (forall w, Lc w -> S w) /\ robust S.

#[local] Hint Constructors ins : core.

Lemma ins_refl : forall w, ins w w.
Proof. induction w; auto. Qed.

Lemma ins_app_fwd : forall a a' b b', ins a a' -> ins b b' -> ins (a ++ b) (a' ++ b').
Proof. intros a a' b b' H Hb. induction H; simpl; auto. Qed.

Lemma ins_reps : forall n t t', ins t t' -> ins t (repeat car n ++ t').
Proof. induction n; simpl; auto. Qed.

Lemma ins_app_inv : forall a b w, ins (a ++ b) w ->
  exists w1 w2, w = w1 ++ w2 /\ ins a w1 /\ ins b w2.
Proof.
  intros a b w H. remember (a ++ b) as ab eqn:E. revert a b E.
  induction H as [|c u v H IH|u v H IH]; intros a b E.
  - exists [], []. destruct a; [|discriminate]. destruct b; [|discriminate]. auto.
  - destruct a as [|c' a].
    + simpl in E. subst b. exists [], (c :: v). simpl. auto using ins_refl.
    + injection E as Ec E. subst c'. destruct (IH a b E) as [w1 [w2 [-> [H1 H2]]]].
      exists (c :: w1), w2. auto.
  - destruct (IH a b E) as [w1 [w2 [-> [H1 H2]]]].
    exists (car :: w1), w2. auto.
Qed.

Lemma ins_cons_inv : forall c t w, ins (c :: t) w ->
  exists i w', w = repeat car i ++ c :: w' /\ ins t w'.
Proof.
  intros c t w H. remember (c :: t) as ct eqn:E. revert c t E.
  induction H as [|a u v H IH|u v H IH]; intros c t E; [discriminate| |].
  - injection E as -> ->. exists 0, v. auto.
  - destruct (IH c t E) as [i [w' [-> H']]]. exists (S i), w'. auto.
Qed.

Lemma ins_reps_inv : forall n t w, ins (repeat car n ++ t) w ->
  exists j w', n <= j /\ w = repeat car j ++ w' /\ ins t w'.
Proof.
  induction n as [|n IH]; intros t w H; simpl in H.
  - exists 0, w. auto with arith.
  - destruct (ins_cons_inv _ _ _ H) as [i [w' [-> H']]].
    destruct (IH t w' H') as [j [w'' [Hj [-> H'']]]].
    exists (i + S j), w''. split; [lia|]. split; [|exact H''].
    rewrite repeat_app, <- app_assoc. reflexivity.
Qed.

Lemma ins_shape : forall a n b w, ins (a ++ x :: repeat car n ++ y :: b) w ->
  exists a' j b', n <= j /\ w = a' ++ x :: repeat car j ++ y :: b'.
Proof.
  intros a n b w H. destruct (ins_app_inv _ _ _ H) as [w1 [w2 [-> [_ H2]]]].
  destruct (ins_cons_inv _ _ _ H2) as [i [w' [-> H']]].
  destruct (ins_reps_inv _ _ _ H') as [j [w'' [Hj [-> H'']]]].
  destruct (ins_cons_inv _ _ _ H'') as [i' [b' [-> _]]].
  exists (w1 ++ repeat car i), (j + i'), b'. split; [lia|].
  rewrite repeat_app. repeat (rewrite <- app_assoc; simpl). reflexivity.
Qed.

Lemma ins_shape2 : forall a m c b w, ins (a ++ x :: repeat car m ++ c ++ y :: b) w ->
  exists a' c' b', w = a' ++ x :: repeat car m ++ c' ++ y :: b'.
Proof.
  intros a m c b w H. destruct (ins_app_inv _ _ _ H) as [w1 [w2 [-> [_ H2]]]].
  destruct (ins_cons_inv _ _ _ H2) as [i [w' [-> H']]].
  destruct (ins_reps_inv _ _ _ H') as [j [w'' [Hj [-> H'']]]].
  destruct (ins_app_inv _ _ _ H'') as [c1 [w3 [-> [_ H3]]]].
  destruct (ins_cons_inv _ _ _ H3) as [i' [b' [-> _]]].
  exists (w1 ++ repeat car i), (repeat car (j - m) ++ c1 ++ repeat car i'), b'.
  replace j with (m + (j - m)) by lia. rewrite repeat_app.
  repeat (rewrite <- app_assoc; simpl). replace (m + (j - m) - m) with (j - m) by lia.
  reflexivity.
Qed.

(** ** Part (a): R = rho(Lc) is the least robust repair *)

Lemma Lc_R : forall w, Lc w -> R w.
Proof. intros w [u [v ->]]. exists u, v, 0. reflexivity. Qed.

Lemma R_robust : robust R.
Proof.
  intros u v [a [b [n ->]]] H. destruct (ins_shape _ _ _ _ H) as [a' [j [b' [_ ->]]]].
  exists a', b', j. reflexivity.
Qed.

Theorem rho_eq : forall w, R w <-> (Lc w \/ exists u, Lc u /\ ins u w).
Proof.
  intros w. split.
  - intros [u [v [n ->]]]. right. exists (u ++ x :: y :: v). split; [exists u, v; reflexivity|].
    apply ins_app_fwd; [apply ins_refl|]. constructor. apply ins_reps. constructor. apply ins_refl.
  - intros [H|[u [Hu Hi]]]; [apply Lc_R; exact H|]. apply (R_robust u); [apply Lc_R|]; assumption.
Qed.

Theorem R_least : repair R /\ forall S, repair S -> forall w, R w -> S w.
Proof.
  split; [split; [exact Lc_R|exact R_robust]|].
  intros S [HL HS] w [u [v [n ->]]]. apply (HS (u ++ x :: y :: v)).
  - apply HL. exists u, v. reflexivity.
  - apply ins_app_fwd; [apply ins_refl|]. constructor. apply ins_reps. constructor. apply ins_refl.
Qed.

(** ** Part (b): every W+ superset of R overshoots *)

Lemma upd_reps : forall j n t c, j < n ->
  upd (repeat car n ++ t) j c = repeat car j ++ c :: repeat car (n - S j) ++ t.
Proof.
  induction j as [|j IH]; intros [|n] t c Hj; try lia; simpl.
  - rewrite Nat.sub_0_r. reflexivity.
  - rewrite IH by lia. reflexivity.
Qed.

Lemma reps_mismatch : forall n a v t,
  repeat car n ++ y :: v = repeat car a ++ z :: t -> False.
Proof.
  induction n as [|n IH]; intros [|a] v t E; simpl in E; injection E; intros; subst; eauto.
Qed.

Lemma not_R : forall a b, ~ R (x :: repeat car a ++ z :: repeat car b ++ [y]).
Proof.
  intros a b [u [v [n E]]]. destruct u as [|c u].
  - simpl in E. injection E as E. symmetry in E. exact (reps_mismatch _ _ _ _ E).
  - simpl in E. injection E as _ E.
    assert (Hin : In x (repeat car a ++ z :: repeat car b ++ [y])).
    { rewrite E. apply in_or_app. right. left. reflexivity. }
    apply in_app_or in Hin. destruct Hin as [Hin|[Hin|Hin]].
    + apply repeat_spec in Hin. auto.
    + auto.
    + apply in_app_or in Hin. destruct Hin as [Hin|[Hin|[]]]; [apply repeat_spec in Hin|]; auto.
Qed.

Theorem W_overshoots : forall f, (forall w, R w -> psem f w) -> exists w, psem f w /\ ~ R w.
Proof.
  intros f Hsup. remember (S (size f)) as n eqn:En.
  assert (H0 : psem f (x :: repeat car n ++ [y])).
  { apply Hsup. exists [], [], n. reflexivity. }
  destruct (pb_free _ _ H0) as [F [HF Hu]].
  destruct (pigeon n F) as [j [Hj Hn]]; [lia|].
  exists (x :: repeat car j ++ z :: repeat car (n - S j) ++ [y]). split.
  - specialize (Hu (S j) z Hn). simpl in Hu. rewrite upd_reps in Hu by exact Hj. exact Hu.
  - apply not_R.
Qed.

Theorem R_not_W : ~ exists f, forall w, psem f w <-> R w.
Proof.
  intros [f Hf]. destruct (W_overshoots f) as [w [H1 H2]]; [intros w; apply Hf|].
  apply H2. apply Hf. exact H1.
Qed.

(** ** Parts (c), (d): the separating repairs M_m and the non-existence results *)

Lemma gmatch_star_split : forall (p : pattern C) (w : list C),
  gmatch (Star :: p) w <-> exists a b, w = a ++ b /\ gmatch p b.
Proof.
  intros p w. split.
  - intros H. induction w as [|c w IH].
    + exists [], []. split; [reflexivity|]. inversion H; subst. exact H1.
    + apply gmatch_star_inv in H. destruct H as [H|[c' [s' [E H]]]].
      * exists [], (c :: w). auto.
      * injection E as -> ->. destruct (IH H) as [a [b [-> Hb]]]. exists (c' :: a), b. auto.
  - intros [a [b [-> Hb]]]. induction a as [|c a IH]; simpl.
    + apply gm_star_nil. exact Hb.
    + apply gm_star_cons. exact IH.
Qed.

Lemma gmatch_lits_app : forall (l : list C) (p : pattern C) (w : list C),
  gmatch (map Lit l ++ p) w <-> exists b, w = l ++ b /\ gmatch p b.
Proof.
  induction l as [|c l IH]; intros p w; simpl.
  - split; [intros H; exists w; auto|intros [b [-> H]]; exact H].
  - rewrite gmatch_lit_inv. split.
    + intros [s' [-> H]]. apply IH in H. destruct H as [b [-> H]]. exists b. auto.
    + intros [b [-> H]]. exists (l ++ b). split; [reflexivity|]. apply IH. eauto.
Qed.

Lemma gmatch_star_end : forall w : list C, gmatch [Star] w.
Proof. intros w. apply gmatch_star_split. exists w, []. rewrite app_nil_r. split; [reflexivity|constructor]. Qed.

(** "*x^ky*" and "*x^m*y*" *)
Definition pat_k (k : nat) : pattern C :=
  Star :: map Lit (x :: repeat car k ++ [y]) ++ [Star].
Definition pat_m (m : nat) : pattern C :=
  Star :: map Lit (x :: repeat car m) ++ Star :: map Lit [y] ++ [Star].

Lemma pat_k_sem : forall k w,
  gmatch (pat_k k) w <-> exists a b, w = a ++ x :: repeat car k ++ y :: b.
Proof.
  intros k w. unfold pat_k. rewrite gmatch_star_split. split.
  - intros [a [b [-> H]]]. apply gmatch_lits_app in H. destruct H as [b' [-> _]].
    exists a, b'. simpl. rewrite <- ?app_assoc. reflexivity.
  - intros [a [b ->]]. exists a, (x :: repeat car k ++ y :: b). split; [reflexivity|].
    apply gmatch_lits_app. exists b. split; [|apply gmatch_star_end].
    simpl. rewrite <- ?app_assoc. reflexivity.
Qed.

Lemma pat_m_sem : forall m w,
  gmatch (pat_m m) w <-> exists a c b, w = a ++ x :: repeat car m ++ c ++ y :: b.
Proof.
  intros m w. unfold pat_m. rewrite gmatch_star_split. split.
  - intros [a [b [-> H]]]. apply gmatch_lits_app in H. destruct H as [b1 [-> H]].
    apply gmatch_star_split in H. destruct H as [c [b2 [-> H]]].
    apply gmatch_lits_app in H. destruct H as [b [-> _]].
    exists a, c, b. reflexivity.
  - intros [a [c [b ->]]]. exists a, (x :: repeat car m ++ c ++ y :: b). split; [reflexivity|].
    apply gmatch_lits_app. exists (c ++ y :: b). split; [reflexivity|].
    apply gmatch_star_split. exists c, (y :: b). split; [reflexivity|].
    apply gmatch_lits_app. exists b. split; [reflexivity|apply gmatch_star_end].
Qed.

Fixpoint ors (k : nat) : pb :=
  match k with 0 => PFalse | S k' => POr (ors k') (PAt (pat_k k')) end.

Lemma ors_sem : forall n w, psem (ors n) w <-> exists k, k < n /\ gmatch (pat_k k) w.
Proof.
  induction n as [|n IH]; intros w; simpl.
  - split; [contradiction|intros [k [Hk _]]; lia].
  - rewrite IH. split.
    + intros [[k [Hk H]]|H]; [exists k; split; [lia|exact H]|exists n; auto].
    + intros [k [Hk H]]. destruct (Nat.eq_dec k n) as [->|Hne]; [right; exact H|].
      left. exists k. split; [lia|exact H].
Qed.

(** M_m = ⋃_{k<m} "*x^ky*" ∪ "*x^m*y*" *)
Definition M (m : nat) : pb := POr (ors m) (PAt (pat_m m)).

Lemma M_sem : forall m w, psem (M m) w <->
  (exists k a b, k < m /\ w = a ++ x :: repeat car k ++ y :: b) \/
  (exists a c b, w = a ++ x :: repeat car m ++ c ++ y :: b).
Proof.
  intros m w. unfold M. simpl. rewrite ors_sem, pat_m_sem. split.
  - intros [[k [Hk H]]|H]; [left|right; exact H].
    apply pat_k_sem in H. destruct H as [a [b ->]]. exists k, a, b. auto.
  - intros [[k [a [b [Hk ->]]]]|H]; [left|right; exact H].
    exists k. split; [exact Hk|]. apply pat_k_sem. eauto.
Qed.

Lemma R_M : forall m w, R w -> psem (M m) w.
Proof.
  intros m w [a [b [n ->]]]. apply M_sem. destruct (lt_dec n m) as [Hn|Hn].
  - left. exists n, a, b. auto.
  - right. exists a, (repeat car (n - m)), b.
    replace n with (m + (n - m)) at 1 by lia. rewrite repeat_app, <- app_assoc. reflexivity.
Qed.

Lemma M_robust : forall m, robust (psem (M m)).
Proof.
  intros m u v Hu Hi. apply M_sem in Hu. destruct Hu as [[k [a [b [Hk ->]]]]|[a [c [b ->]]]].
  - destruct (ins_shape _ _ _ _ Hi) as [a' [j [b' [Hj ->]]]]. apply R_M. exists a', b', j. reflexivity.
  - destruct (ins_shape2 _ _ _ _ _ Hi) as [a' [c' [b' ->]]]. apply M_sem. right. eauto.
Qed.

Lemma M_repair : forall m, repair (psem (M m)).
Proof. intros m. split; [intros w H; apply R_M, Lc_R, H|apply M_robust]. Qed.

Lemma M_excludes : forall w, ~ R w -> ~ psem (M (S (length w))) w.
Proof.
  intros w HR H. apply M_sem in H. destruct H as [[k [a [b [_ E]]]]|[a [c [b E]]]].
  - apply HR. exists a, b, k. exact E.
  - apply (f_equal (@length C)) in E. rewrite !app_length in E. simpl in E.
    rewrite app_length, repeat_length in E. simpl in E. lia.
Qed.

Theorem no_least_W : ~ exists f, repair (psem f) /\
  forall g, repair (psem g) -> forall w, psem f w -> psem g w.
Proof.
  intros [f [Hf Hleast]].
  destruct (W_overshoots f) as [w [H1 H2]]; [apply (proj2 R_least); exact Hf|].
  apply (M_excludes w H2). apply (Hleast _ (M_repair _)). exact H1.
Qed.

Theorem no_minimal_W : ~ exists f, repair (psem f) /\
  forall g, repair (psem g) -> (forall w, psem g w -> psem f w) -> forall w, psem f w -> psem g w.
Proof.
  intros [f [[HfL HfR] Hmin]].
  destruct (W_overshoots f) as [w [H1 H2]]; [apply (proj2 R_least); split; assumption|].
  assert (Hrep : repair (psem (PAnd f (M (S (length w)))))).
  { split.
    - intros u Hu. split; [apply HfL, Hu|apply (proj1 (M_repair _)), Hu].
    - intros u v [Hu1 Hu2] Hi. split; [apply (HfR u); assumption|apply (M_robust _ u); assumption]. }
  apply (M_excludes w H2).
  apply (Hmin _ Hrep (fun u Hu => proj1 Hu) w H1).
Qed.

End NoLeast.

Print Assumptions rho_eq.
Print Assumptions R_least.
Print Assumptions W_overshoots.
Print Assumptions R_not_W.
Print Assumptions no_least_W.
Print Assumptions no_minimal_W.
