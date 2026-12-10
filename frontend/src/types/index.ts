
export interface Project {
  project_id?: string;
  _id?: string;
  id?: string;
  name: string;
  description: string;
  status?: string;
  client_id?: string;
  business_analyst_id?: string | null;
  created_at?: string;
  updated_at?: string;
}
