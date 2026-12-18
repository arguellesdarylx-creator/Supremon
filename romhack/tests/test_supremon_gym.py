import sys
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS_DIR))
import apply_supremon_gym as gym


class SupremonGymPatchTests(unittest.TestCase):
    def test_hazel_party_replaces_brock_party_with_two_supremon(self):
        source = """static const struct TrainerMonNoItemCustomMoves sParty_LeaderBrock[] = {
    {
        .iv = 0,
        .lvl = 12,
        .species = SPECIES_GEODUDE,
        .moves = {MOVE_TACKLE, MOVE_DEFENSE_CURL, MOVE_NONE, MOVE_NONE},
    },
    {
        .iv = 0,
        .lvl = 14,
        .species = SPECIES_ONIX,
        .moves = {MOVE_TACKLE, MOVE_BIND, MOVE_ROCK_TOMB, MOVE_NONE},
    },
};
"""
        result = gym.transform_brock_party(source)
        self.assertIn(".lvl = 10", result)
        self.assertIn(".species = SPECIES_BULBASAUR", result)
        self.assertIn("MOVE_LEECH_SEED", result)
        self.assertIn(".lvl = 12", result)
        self.assertIn(".species = SPECIES_CATERPIE", result)
        self.assertNotIn("SPECIES_GEODUDE", result)
        self.assertNotIn("SPECIES_ONIX", result)

    def test_leader_portrait_gender_and_name_are_rebranded(self):
        source = """    [TRAINER_LEADER_BROCK] = {
        .trainerClass = TRAINER_CLASS_LEADER,
        .encounterMusic_gender = TRAINER_ENCOUNTER_MUSIC_MALE,
        .trainerPic = TRAINER_PIC_LEADER_BROCK,
        .trainerName = _("BROCK"),
        .items = {},
        .doubleBattle = FALSE,
    },
"""
        result = gym.transform_hazel_trainer(source)
        self.assertIn("TRAINER_ENCOUNTER_MUSIC_FEMALE", result)
        self.assertIn("TRAINER_PIC_LEADER_ERIKA", result)
        self.assertIn('_("HAZEL")', result)
        self.assertIn("[TRAINER_LEADER_BROCK]", result)

    def test_only_dialogue_literals_are_rebranded(self):
        source = (
            '    .string "BROCK says my rock-hard team will win. TM39 contains ROCK TOMB.\\n"\n'
            "    trainerbattle_single TRAINER_LEADER_BROCK, Text_BrockIntro\n"
            "    giveitem ITEM_TM39\n"
        )
        result = gym.rebrand_strings(source)
        self.assertIn("HAZEL", result)
        self.assertIn("garden-strong", result)
        self.assertIn("TM09", result)
        self.assertIn("BULLET SEED", result)
        self.assertIn("TRAINER_LEADER_BROCK", result)
        self.assertIn("ITEM_TM39", result)

    def test_map_labels_rebrand_but_flags_remain_stable(self):
        source = "PewterCity_Gym_EventScript_Brock trainerbattle_single TRAINER_LEADER_BROCK FLAG_DEFEATED_BROCK"
        result = gym.rebrand_map_references(source)
        self.assertIn("LumenTown_VerdantGarden_EventScript_Hazel", result)
        self.assertIn("TRAINER_LEADER_BROCK", result)
        self.assertIn("FLAG_DEFEATED_BROCK", result)


if __name__ == "__main__":
    unittest.main()
