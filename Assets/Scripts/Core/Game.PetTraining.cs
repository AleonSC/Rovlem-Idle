using System;

namespace Lemrov
{
    /// <summary>Pet training: spend coins to raise an owned pet's XP bonus (<see cref="PetTraining"/>).</summary>
    public sealed partial class Game
    {
        /// <summary>Training levels bought for this pet (0 when not found).</summary>
        public int PetTrainingLevel(string petId)
        {
            PetRecord rec;
            return State.Pets.TryGetValue(petId ?? "", out rec) ? rec.Training : 0;
        }

        /// <summary>Null if you can train the pet now (found, not maxed, the coins), else why not.</summary>
        public string CanTrainPet(string petId)
        {
            if (Content.Pet(petId) == null) return "No such pet";
            PetRecord rec;
            if (!State.Pets.TryGetValue(petId, out rec)) return "Find this pet first";
            if (rec.Training >= PetTraining.MaxLevel) return "Fully trained";
            long cost = PetTraining.NextCost(rec.Training);
            if (!State.Bank.Has(ItemIds.Coins, cost)) return "Needs " + Util.Format.Whole(cost) + " coins";
            return null;
        }

        /// <summary>Pay for the pet's next training level.</summary>
        public bool TrainPet(string petId, out string reason)
        {
            reason = CanTrainPet(petId);
            if (reason != null) return false;
            var rec = State.Pets[petId];
            long cost = PetTraining.NextCost(rec.Training);
            State.Bank.TryRemove(ItemIds.Coins, cost);
            State.Stats.Add(Stat.CoinsSpent, cost);
            State.Stats.Add(Stat.PetTrainingCoins, cost);
            rec.Training++;
            return true;
        }
    }
}
