using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>
    /// Why a Slayer poster wants its target: a line some of them carry (<see cref="GameRules.SlayerReasonChance"/>), a joke most
    /// of the time and now and then a real reason. Only words: nothing in the game reads them. A poster saves its line's key
    /// (<see cref="SlayerTask.Why"/>, "troll/2": the target and the place in its list), so add lines at a list's end and never
    /// move or take one out.
    /// </summary>
    public static class SlayerReasons
    {
        /// <summary>The key of the lines that fit any monster.</summary>
        public const string Any = "any";
        /// <summary>The longest line a small poster has room for.</summary>
        public const int MaxLength = 72;

        /// <summary>By target id. In each list the serious one comes last (of the first five).</summary>
        static readonly Dictionary<string, string[]> lines = new Dictionary<string, string[]>
        {
            { "chicken", new[] {
                "Crossed the road. Refuses to say why.",
                "Woke the whole town at 4 a.m. Every day. On purpose.",
                "Pecked the tax collector. The town quietly raised the reward.",
                "Knows which came first and won't tell.",
                "Carries a sickness that is emptying the coops.",
            } },
            { "field_cow", new[] {
                "Stood in the road. Looked at the mayor until he left.",
                "Ate the wedding flowers. Then the hat.",
                "Learned to open gates. Is teaching the others.",
                "Moos during speeches. Always at the good part.",
                "Gone wild and trampled a farmhand. Next time could be worse.",
            } },
            { "goblin", new[] {
                "Sold the mayor his own hat. Twice.",
                "Opened a toll booth on a road that never needed one.",
                "Swapped the town bell for a smaller, worse bell.",
                "Ran for mayor. Nearly won.",
                "Took the winter grain. There are children to feed.",
            } },
            { "bandit", new[] {
                "Robbed a coach, then complained about the seats.",
                "Stole every wanted poster in town except this one.",
                "Wears the same mask as the baker. The baker wants it settled.",
                "Took one sock from every house on the road.",
                "Ambushed a healer's cart. The medicine never arrived.",
            } },
            { "wild_ox", new[] {
                "Has its own opinion about who the road belongs to.",
                "Won the ploughing contest. Nobody entered it.",
                "Charged a red door. The door's family wants justice.",
                "Scratched its back on the bridge. We need a new bridge.",
                "Keeps turning carts over. A driver is still in bed.",
            } },
            { "skeleton", new[] {
                "Rattling after midnight. Eleven complaints so far.",
                "Keeps joining the choir. Can't sing. No lungs.",
                "Owes two hundred years of rent.",
                "Was dug up by a dog. Kept the dog.",
                "Someone woke them. Their families want them laid to rest.",
            } },
            { "barrow_viper", new[] {
                "Was sold as a rope. Three times.",
                "Hissed at the vicar. He hissed back. It's gone too far.",
                "Shed its skin on the bishop's chair.",
                "Keeps being mistaken for a draught excluder.",
                "Its bite is slow, and the healer is two days away.",
            } },
            { "troll", new[] {
                "Ate a bridge. Still charges the toll.",
                "Asked three riddles. All of them were rude.",
                "Sat on the inn. The inn was open.",
                "Borrowed a cow. Returned soup.",
                "Holds the north pass. Two caravans never came home.",
            } },
            { "giant_spider", new[] {
                "Offered to knit scarves. Nobody has seen the choir since.",
                "Eight legs, one shoe stolen from each of eight people.",
                "Moved into the town hall. Attends every meeting.",
                "Caught the mayor. Let him go. Said he was stringy.",
                "The goat path is all web now, and two goatherds are missing.",
            } },
            { "wyvern", new[] {
                "Took the chapel roof for a nest. The choir is cold.",
                "Keeps stealing laundry. Prefers silk.",
                "Carried off two sheep, a goat and a very confused priest.",
                "Landed in the duke's soup.",
                "Hunts too near the village. The shepherds won't go out.",
            } },
            { "snow_wolf", new[] {
                "Ate the homework of an entire school.",
                "Howls the right tune in the wrong key.",
                "Blew a house down. The pigs are pressing charges.",
                "Has been sleeping in the innkeeper's bed. Left hairs.",
                "The pack comes lower each winter. They've reached the farms.",
            } },
            { "harpy", new[] {
                "Joined the choir uninvited. Hits notes that aren't there.",
                "Stole every wig in the courthouse. Is wearing them.",
                "Critiques travellers from above. Loudly. Accurately.",
                "Dropped a tortoise on the poet. Again.",
                "They wait over the high pass. The last party had no survivors.",
            } },
            { "stone_golem", new[] {
                "Stood in the mine's doorway for a week. Never said excuse me.",
                "Posed as a statue. Won an award.",
                "Fell asleep on the only road out of town.",
                "Stepped on the foreman's lunch. It was a good lunch.",
                "Their maker is long dead. Nobody else can tell them to stop.",
            } },
            { "gem_moth", new[] {
                "Ate a hole in the duchess's best coat. She was in it.",
                "Drawn to the lighthouse. Ships drawn to the moth.",
                "Laid eggs in the jeweller's window. He sold three.",
                "Ate the crown. Left the hat part.",
                "The miners breathed the dust off its wings. They can't get up.",
            } },
            { "wraith", new[] {
                "Haunting without a permit.",
                "Walked through a wall at bath time. Didn't apologise.",
                "Whispers the endings of books to people still reading them.",
                "Moaned through a whole wedding. Some blame the groom.",
                "Those who hear their name called from the marsh don't return.",
            } },
            { "will_o_wisp", new[] {
                "Gave directions. Every one of them was a pond.",
                "Posed as a lantern. Got promoted to street light.",
                "Leads the night watch in circles. They've made friends.",
                "Keeps reading over people's shoulders. Helpful, but damp.",
                "Nine followed its light this month. None came back.",
            } },
            { "frost_giant", new[] {
                "Sneezed. The harbour froze.",
                "Used the lighthouse as a toothpick.",
                "Built a snowman on top of the tavern. During opening hours.",
                "Put the whole lake in a drink, for the ice.",
                "Winter follows them south. The farms won't last another.",
            } },
            { "elder_drake", new[] {
                "Lit a candle. Also the rest of the street.",
                "Called the royal treasury \"a nice start\".",
                "Sleeps on four tons of unpaid taxes.",
                "Ate a hero. Complained about the armour.",
                "Burned three villages in a night. There can't be a fourth.",
            } },
            { "phoenix", new[] {
                "Died on Tuesday. Back on Wednesday. Wants its things.",
                "Set fire to the fire brigade.",
                "Keeps claiming on its life insurance.",
                "Sat on the bakery roof. The bread has never been better.",
                "Where it rises next, a whole valley burns with it.",
            } },
            { "rift_stalker", new[] {
                "Stole next Tuesday.",
                "Arrives before the invitations are sent.",
                "Folded the postman. He's fine, but he fits in an envelope.",
                "Will be reported tomorrow. We're getting ahead of it.",
                "Every one that slips through makes the tear wider.",
            } },
            { "astral_titan", new[] {
                "Leaned on the moon. It's crooked now.",
                "Moved the stars around. The sailors are very upset.",
                "Sat down. We lost a mountain.",
                "Blocks the sun from noon until three.",
                "When they stir, the sky cracks. Don't let them wake.",
            } },
            { "troll_cave", new[] {
                "Strange smells, stranger singing. The neighbours have had enough.",
                "They're digging under the town, and they've started knocking.",
                "The soup smells wonderful. That's what worries us.",
                "Something down there answers the echo. Wrongly.",
                "Eleven miners went in. Their families still keep a lamp lit.",
            } },
            { Any, new[] {
                "The reason is torn off. It looked bad.",
                "Unpaid tavern bill. A big one.",
                "The mayor's nephew lost a bet.",
                "Looked at the king funny.",
                "Witnesses are too frightened to say.",
                "Nobody remembers. The reward still stands.",
                "Loud chewing.",
                "For what happened at the old mill. No one talks about it.",
            } },
        };

        internal static IEnumerable<KeyValuePair<string, string[]>> All { get { return lines; } }

        /// <summary>A target's own lines (null: it has none yet).</summary>
        public static string[] Of(string targetId) { string[] v; return targetId != null && lines.TryGetValue(targetId, out v) ? v : null; }

        /// <summary>The line of a poster's key, or null (it has none, or one that isn't this target's or doesn't exist).</summary>
        public static string Text(SlayerTask t)
        {
            if (t == null || t.Why == null) return null;
            int cut = t.Why.IndexOf('/'), n;
            if (cut < 0 || !int.TryParse(t.Why.Substring(cut + 1), out n)) return null;
            string whose = t.Why.Substring(0, cut);
            var list = whose == t.TargetId || (whose == Any && !t.IsDungeon) ? Of(whose) : null;
            return list != null && n >= 0 && n < list.Length ? list[n] : null;
        }

        /// <summary>A new poster's key, or null: most have a line of the target's own, a few monsters' one that fits any.</summary>
        internal static string Roll(string targetId, bool dungeon, IRng rng)
        {
            bool has = rng.NextDouble() < GameRules.SlayerReasonChance, any = rng.NextDouble() < GameRules.SlayerReasonAny;
            double which = rng.NextDouble();
            string whose = !dungeon && (any || Of(targetId) == null) ? Any : targetId;
            var list = has ? Of(whose) : null;
            return list == null ? null : whose + "/" + (int)(which * list.Length);
        }
    }
}
