export interface Monster {
  name: string;
  health: number;
  attack: Attack[];
  armor: number;
  spell: string[];
  resistances: string[];
  immunities: string[];
  other: string[];
  spellSave: number;
  spellAttack: number;
  customFields: CustomField[];
}

export interface Character {
  name: string;
  health: number;
  attack: Attack[];
  armor: number;
  spell: string[];
  resistances: string[];
  immunities: string[];
  stats: Stats;
  prof: string;
  spellSave: number;
  spellAttack: number;
  customFields: CustomField[];
}

interface Attack {
  name: string;
  description: string;
  damage: string;
  bonus: number;
}

interface Stats {
  strength: number;
  dexterity: number;
  intelligence: number;
  charisma: number;
  wisdom: number;
  constitution: number;
}

export interface EmptyCard {
    name: string;
    customFields: CustomField[];
}

//"text" | "textarea" | "number" | "checkbox" | "select".
type CustomField =
  | { label: string; type: "text"; value: string }
  | { label: string; type: "textarea"; value: string }
  | { label: string; type: "number"; value: number }
  | { label: string; type: "checkbox"; value: boolean }
  | { label: string; type: "select"; options: string[]; value: string };
