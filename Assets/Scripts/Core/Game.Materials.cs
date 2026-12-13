using System.Collections.Generic;

namespace Lemrov
{
    public sealed partial class Game
    {
        // ---------------- Material choice (NodeDef.Materials, e.g. which bark Inscription uses) ----------------

        /// <summary>The material a recipe uses now: the player's pick, else its first option. Null for normal nodes.</summary>
        public MaterialOption Material(NodeDef node)
        {
            if (node.Materials.Count == 0) return null;
            string id;
            if (State.NodeMaterials.TryGetValue(node.Id, out id))
                foreach (var m in node.Materials) if (m.ItemId == id) return m;
            return node.Materials[0];
        }

        /// <summary>Pick the material a recipe uses, from its next action on. False if it isn't one of the recipe's options.</summary>
        public bool SetMaterial(string skillId, string nodeId, string itemId)
        {
            var node = Content.Node(skillId, nodeId);
            if (node == null || itemId == null) return false;
            foreach (var m in node.Materials)
                if (m.ItemId == itemId)
                {
                    if (m == node.Materials[0]) State.NodeMaterials.Remove(nodeId); // the default needs no save entry
                    else State.NodeMaterials[nodeId] = itemId;
                    InvalidateStats();
                    return true;
                }
            return false;
        }

        /// <summary>Outputs per action from the picked material (1 for normal nodes).</summary>
        public int Yield(NodeDef node)
        {
            var m = Material(node);
            return m == null ? 1 : m.Yield;
        }

        /// <summary>Input <paramref name="i"/> of a node as it is used now: the material slot holds the picked material.</summary>
        public ItemStack Input(NodeDef node, int i)
        {
            var s = node.Inputs[i];
            if (i == 0 && node.Materials.Count > 0) s.ItemId = Material(node).ItemId;
            return s;
        }

        /// <summary>What one action of the node uses up now (see <see cref="Input"/>).</summary>
        public IList<ItemStack> Inputs(NodeDef node)
        {
            if (node.Materials.Count == 0) return node.Inputs;
            var list = new List<ItemStack>(node.Inputs.Count);
            for (int i = 0; i < node.Inputs.Count; i++) list.Add(Input(node, i));
            return list;
        }

        /// <summary>Use up one action's inputs (<see cref="Input"/>), or nothing if any is short.</summary>
        internal void TakeInputs(NodeDef node)
        {
            if (!HasInputs(node)) return;
            for (int i = 0; i < node.Inputs.Count; i++)
            {
                var s = Input(node, i);
                State.Bank.TryRemove(s.ItemId, s.Count);
            }
        }

        public bool HasInputs(NodeDef node)
        {
            for (int i = 0; i < node.Inputs.Count; i++)
            {
                var s = Input(node, i);
                if (!State.Bank.Has(s.ItemId, s.Count)) return false;
            }
            return true;
        }
    }
}
