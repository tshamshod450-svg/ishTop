import { Link } from "react-router-dom";
import { EMPLOYMENT, formatDate, formatSalary, placeOf } from "../utils";

export default function VacancyCard({ vacancy }) {
  return (
    <div className="card vacancy-card">
      <div className="row spread">
        <h3>
          <Link to={`/vacancies/${vacancy.id}`}>{vacancy.title}</Link>
        </h3>
        <span className="muted">{formatDate(vacancy.created_at)}</span>
      </div>
      <div className="muted">{vacancy.company.name}</div>
      <div className="tags">
        <span className="tag">{placeOf(vacancy)}</span>
        <span className="tag">{vacancy.industry}</span>
        <span className="tag">{EMPLOYMENT[vacancy.employment_type]}</span>
      </div>
      <strong>{formatSalary(vacancy.salary_min, vacancy.salary_max)}</strong>
    </div>
  );
}