(* pcc-check: reads a RuleProof proof-carrying certificate and checks its claim with the
   checkers extracted from formal/theories/Pcc.v.

   Trusted here (see docs/infinity/FORMAL_CONTRACT.md, "trusted computing base"): this parser,
   which builds the Coq data the extracted checker receives, and the class-table validation
   below. The checkers themselves are extracted from machine-checked definitions.

   Format: line-oriented, '#' starts a comment. Blocks:
     classes N / class K LO HI     class table (character intervals of each class)
     nfa NAME ... end              i q.. / f q.. / e Q LABEL Q'   (LABEL: '-' or lo-hi,lo-hi)
     sft NAME ... end              i q.. / f q.. / t Q GUARD OUT Q'  (OUT: N | C | S:lo-hi,..)
     stage NAME T B ... end        m A T R (functional bisimulation) / d A T (dead configuration)
     inv NAME ... end              Q S1 S2 ...   (one inclusion-invariant entry per line)
     word NAME x1 x2 ...
     rej NAME ... end              one state set per line ('-' for the empty set)
     wstage NAME T OUTWORD T0 ... end   IDX K E  ('-' for none)
     claim robust A STAGES INV
     claim repair A H STAGES INV1 INV3
     claim least A H STAGES INV1 INV3 INV5
     claim evadable A WORD_C WORD_X WSTAGES REJ
   STAGES / WSTAGES: comma-separated names, '-' for none.
   Exit status: 0 verified, 1 rejected, 2 malformed, 3 resource error (no verdict). *)

open Pcc_checker

exception Malformed of string

let fail fmt = Printf.ksprintf (fun s -> raise (Malformed s)) fmt

let nat s =
  match int_of_string_opt s with
  | Some n when n >= 0 && n < 1 lsl 40 -> n
  | _ -> fail "not a natural number: %S" s

let ivs s : iv =
  if s = "" then fail "empty interval list" else
  List.map (fun p ->
      match String.split_on_char '-' p with
      | [a; b] -> let lo = nat a and hi = nat b in
        if lo > hi then fail "empty interval %s" p else (lo, hi)
      | _ -> fail "bad interval %S" p) (String.split_on_char ',' s)

let words line =
  List.filter (fun w -> w <> "") (String.split_on_char ' ' (String.trim line))

let nfas = Hashtbl.create 16
let sfts = Hashtbl.create 16
let stages = Hashtbl.create 16
let invs = Hashtbl.create 16
let wordsT = Hashtbl.create 16
let rejs = Hashtbl.create 16
let wstages = Hashtbl.create 16
let classes = ref (-1)
let class_iv : (int * int * int) list ref = ref []
let claim = ref None
let max_class = ref (-1)

let note_iv (i : iv) = List.iter (fun (_, hi) -> if hi > !max_class then max_class := hi) i

let fresh tbl kind name =
  if Hashtbl.mem tbl name then fail "%s %s defined twice" kind name

let find tbl kind name =
  match Hashtbl.find_opt tbl name with Some v -> v | None -> fail "unknown %s %s" kind name

let names s = if s = "-" then [] else String.split_on_char ',' s

let parse ic =
  let lineno = ref 0 in
  let next () =
    let rec go () =
      incr lineno;
      let l = input_line ic in
      let l = match String.index_opt l '#' with Some i -> String.sub l 0 i | None -> l in
      if String.trim l = "" then go () else words l
    in go ()
  in
  (match next () with ["PCC"; "1"] -> () | _ -> fail "missing header 'PCC 1'");
  let block f =
    let rec go acc = match next () with ["end"] -> List.rev acc | ws -> go (f ws :: acc) in
    go []
  in
  (try
     while true do
       match next () with
       | ["meta"] | "meta" :: _ -> ()
       | ["classes"; n] -> classes := nat n
       | ["class"; k; lo; hi] -> class_iv := (nat k, nat lo, nat hi) :: !class_iv
       | ["nfa"; name] ->
         fresh nfas "nfa" name;
         let ini = ref [] and fin = ref [] in
         let es = List.concat (block (function
             | "i" :: qs -> ini := !ini @ List.map nat qs; []
             | "f" :: qs -> fin := !fin @ List.map nat qs; []
             | ["e"; q; "-"; q'] -> [(nat q, (None, nat q'))]
             | ["e"; q; l; q'] -> let l = ivs l in note_iv l; [(nat q, (Some l, nat q'))]
             | ws -> fail "bad nfa line: %s" (String.concat " " ws))) in
         Hashtbl.add nfas name { ninit = !ini; nfin = !fin; nes = es }
       | ["sft"; name] ->
         fresh sfts "sft" name;
         let ini = ref [] and fin = ref [] in
         let out s = match s with
           | "N" -> ONone | "C" -> OCopy
           | _ when String.length s > 2 && String.sub s 0 2 = "S:" ->
             let l = ivs (String.sub s 2 (String.length s - 2)) in note_iv l; OSet l
           | _ -> fail "bad output %S" s in
         let es = List.concat (block (function
             | "i" :: qs -> ini := !ini @ List.map nat qs; []
             | "f" :: qs -> fin := !fin @ List.map nat qs; []
             | ["t"; q; g; o; q'] ->
               let g = if g = "-" then None else (let l = ivs g in note_iv l; Some l) in
               [(nat q, ((g, out o), nat q'))]
             | ws -> fail "bad sft line: %s" (String.concat " " ws))) in
         Hashtbl.add sfts name { tinit = !ini; tfin = !fin; tes = es }
       | ["stage"; name; t; b] ->
         fresh stages "stage" name;
         let t = find sfts "sft" t and b = find nfas "nfa" b in
         let mu = ref [] and dead = ref [] in
         ignore (block (function
             | ["m"; a; t; r] -> mu := (nat a, (nat t, nat r)) :: !mu
             | ["d"; a; t] -> dead := (nat a, nat t) :: !dead
             | ws -> fail "bad stage line: %s" (String.concat " " ws)));
         Hashtbl.add stages name { st_t = t; st_b = b; st_mu = List.rev !mu; st_dead = List.rev !dead }
       | ["inv"; name] ->
         fresh invs "inv" name;
         let es = block (function
             | q :: ss -> (nat q, List.map nat ss)
             | [] -> fail "empty inv line") in
         Hashtbl.add invs name es
       | "word" :: name :: xs -> fresh wordsT "word" name; Hashtbl.add wordsT name (List.map nat xs)
       | ["rej"; name] ->
         fresh rejs "rej" name;
         Hashtbl.add rejs name (block (function ["-"] -> [] | ss -> List.map nat ss))
       | ["wstage"; name; t; u; t0] ->
         fresh wstages "wstage" name;
         let t = find sfts "sft" t and u = find wordsT "word" u in
         let opt s = if s = "-" then None else Some (nat s) in
         let steps = block (function
             | [i; k; e] -> ((nat i, opt k), opt e)
             | ws -> fail "bad wstage line: %s" (String.concat " " ws)) in
         Hashtbl.add wstages name (((t, u), nat t0), steps)
       | "claim" :: rest ->
         if !claim <> None then fail "more than one claim";
         claim := Some rest
       | ws -> fail "line %d: unknown directive: %s" !lineno (String.concat " " ws)
     done
   with End_of_file -> ())

(* the class table must partition [0, 0x10FFFF], and every class used must exist *)
let validate_classes () =
  if !classes < 0 then fail "no class table";
  let ivs = List.sort compare (List.map (fun (k, lo, hi) -> (lo, hi, k)) !class_iv) in
  let next = List.fold_left (fun expect (lo, hi, k) ->
      if lo <> expect then fail "class table: gap or overlap at %d" lo;
      if hi < lo then fail "class table: empty interval";
      if k >= !classes then fail "class table: class %d out of range" k;
      hi + 1) 0 ivs in
  if next <> 0x110000 then fail "class table does not cover all code points";
  let seen = Array.make !classes false in
  List.iter (fun (_, _, k) -> seen.(k) <- true) ivs;
  Array.iteri (fun k b -> if not b then fail "class %d has no characters" k) seen;
  if !max_class >= !classes then fail "a label uses class %d >= %d" !max_class !classes

let run () =
  let ic = if Array.length Sys.argv > 1 then open_in Sys.argv.(1) else stdin in
  parse ic;
  validate_classes ();
  let st s = List.map (find stages "stage") (names s) in
  let nfa = find nfas "nfa" and inv = find invs "inv" in
  match !claim with
  | Some ["robust"; a; s; i] -> "robust", check_robust (nfa a) (st s) (inv i)
  | Some ["repair"; a; h; s; i1; i3] -> "repair", check_repair (nfa a) (nfa h) (st s) (inv i1) (inv i3)
  | Some ["least"; a; h; s; i1; i3; i5] ->
    "least", check_least (nfa a) (nfa h) (st s) (inv i1) (inv i3) (inv i5)
  | Some ["evadable"; a; c; x; w; r] ->
    let ws = List.map (find wstages "wstage") (names w) in
    "evadable", check_evadable (nfa a) (find wordsT "word" c) (find wordsT "word" x) ws (find rejs "rej" r)
  | Some ws -> fail "bad claim: %s" (String.concat " " ws)
  | None -> fail "no claim"

let () =
  match run () with
  | (kind, true) -> Printf.printf "VERIFIED %s\n" kind; exit 0
  | (kind, false) -> Printf.printf "REJECTED %s\n" kind; exit 1
  | exception Malformed m -> Printf.printf "MALFORMED %s\n" m; exit 2
  | exception Sys_error m -> Printf.printf "MALFORMED %s\n" m; exit 2
  | exception Stack_overflow -> Printf.printf "ERROR stack overflow (no verdict)\n"; exit 3
  | exception Out_of_memory -> Printf.printf "ERROR out of memory (no verdict)\n"; exit 3
