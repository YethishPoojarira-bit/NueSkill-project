export interface Assignment {
  assignmentId: number;
  title: string;
  type?: string;
  description?: string;
  timeLimitMinutes?: number;
  skillId:string;
  skillName: string;
  practicesId: string; 
  practiceName: string;
  difficultyLevel?: string | null;
}


export interface Practice {
  Skill: Skill[];
  practicesId: string; 
  name: string;
}

export interface Skill {
  skillName: any;
  skillId: string;
  practicesId: string; 
  name: string;
  level: string;
}
