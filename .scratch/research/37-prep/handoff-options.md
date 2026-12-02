# Ticket 37: Template and storage handoffs

## Template boundary

A snapshot holds the schema data for one generation. Admission is the host's
check before it starts a request. The host selects the snapshot at admission.

- [V] Ticket 33, B22 and B26, gives the host ownership of admission and
  generation selection. Includes and imports share the admitted generation.
  Ticket 31, decision 14, keeps the index cache within one render.
- [V] `src/template/engine.rs`, `TemplateEngine::new`, loads the schema service.
  It gives the same `Arc` to `schema` and the three query namespaces.
- [V] `src/template/engine/schema.rs`, `SchemaOps::register`, puts the service
  into a state extension at namespace access. That extension does not select
  a generation. `select_entry_value` forms the template entry object.
- [V] `src/template/engine/cache.rs`, `cached`, retains successful loads for
  one render. It does not retain failures. A retry must not select a new
  generation for the request.
- [V] MiniJinja 3.0.1, `source/src/vm/state.rs` in the local `.rust-docs` cache,
  provides typed state extensions. Extension storage does not select a
  generation. The Rust [`Arc` docs][arc] distinguish shared ownership from
  thread safety of the contents.

[P] Start with an engine that receives the host's admitted snapshot. Keep the
checker and template view on the same resolved field data. Do not give helpers
access to the current host state. Keep `schema` and its `value`, `label`, and
`extra` entry data. The current registration shape can use this engine.

[P] A reusable engine can receive the snapshot as a render input instead.
It needs more changes to the schema and query helpers. Measure setup cost
before adopting it. With either engine, never reuse a captured service for
another generation. Reject a host lookup on each helper call: one render can
mix generations.

[P] Give a child schema a select override. Use distinct values and metadata
in each generation. Publish the new generation at a synchronization gate
between template reads. Do not use a sleep. Check these results:

1. The active render keeps the old metadata in the top template and in its
   includes and imports. Its class query uses the old hierarchy.
2. The checker accepts the old value and rejects the new value for the old
   generation. It gives the opposite results for the new generation.
3. The next render uses the new generation. A failed reload blocks a new
   check and leaves an active render's inputs unchanged.
4. An earlier success cannot replace a later failure. An earlier failure
   cannot replace a later success.

## Storage boundary

The descendant closure contains every ancestor and descendant pair. A dense
index is an integer position for a class in the graph's class table.

- [V] `src/schema/builder.rs`, `SchemaBuilder::inherit_fields`, copies ordered
  map entries. `src/schema/fields.rs`, `SchemaFieldType::Select`, holds a
  shared select payload. A map copy does not copy all the select entries.
- [V] `src/schema/graph/adjacency.rs`, `SchemaAdjacency::build_csr`, packs
  direct edges into offsets and targets. The Rust compiler's [`VecGraph`][vg]
  also packs direct edges. This precedent does not measure traces.
- [V] `src/schema/graph.rs`, `DescendantAccumulator::new`, uses one `BitVec`
  as scratch space. `SchemaGraph::hierarchy` forms named sets from dense
  indices. A chain of `n` classes has `n(n - 1) / 2` descendant pairs.

[V] `DescendantAccumulator::merge_child_into` can visit a descendant through
several children. It skips a child only if it already saw that child.
`accumulate` also sorts the output by topological rank.

[V] A synthetic graph has three layers of width `n`. Each class has an edge
to every class in the next layer. Each root scans the leaf list of each middle
class. At width 64, the probe counts 8,192 direct edges, 12,288 descendant
pairs, and 262,144 inner visits. It does not measure Rust execution time.
The bound in the `descendant_indices` comment omits these repeated visits.

[P] Keep the current storage for the first change. Compare the alternatives
only if the measurements show a cost:

- A field overlay avoids some map copies. It adds work at lookup or
  materialization. It must preserve parent order, exclusions, overrides,
  and field enumeration.
- A vector per node removes offset arithmetic from direct edge access.
  It does not reduce the descendant set. It adds per-node storage.
- Dense closure indices can reduce retained name storage. On-demand traversal
  avoids unused sets but moves work to readers. Both options must preserve
  order and failed-parent filtering.
- A different scratch structure can remove the `bit-vec` dependency. It does
  not remove closure storage or repeated scans.

[P] Measure phase time and peak memory for field merge, adjacency, closure,
and publication. Use the example vault, a chain, a wide tree, and a graph
with shared descendants. Keep an old reader active during a reload to
measure two live snapshots. If closure dominates, compare dense closure
indices and traversal first. Preserve exact cycle membership and output order.

[H] No isolated measurements compare the layout options on traces. The
synthetic result supports a benchmark priority, not a storage change.

[arc]: https://doc.rust-lang.org/std/sync/struct.Arc.html
[vg]: https://doc.rust-lang.org/nightly/nightly-rustc/rustc_data_structures/graph/vec_graph/struct.VecGraph.html
