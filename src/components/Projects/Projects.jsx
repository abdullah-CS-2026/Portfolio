import React from 'react';
import projects from '../../assets/projects.json';
import './Projects.css';
import { AiFillGithub } from 'react-icons/ai';
import { FiExternalLink } from "react-icons/fi";

export const Projects = () => {
  return (
    <section className="projects-section" id="Work">
      <div className="projects-container">
        <h2 className="projects-title">My Work</h2>
        <p className="projects-subtitle">
          Showcasing my projects built using modern technologies including React.js and C++.
        </p>

        <div className="projects-grid">
          

          {projects.map((project) => (
  <div
    key={project.id}
    className={`project-card ${project.id === 1 || project.id === 2 || project.id === 3 ? "featured-card" : ""}`}
  >
    {(project.id === 1 || project.id === 2 || project.id === 3) && (
      <span className="featured-badge">⭐ Featured</span>
    )}

    <div className="card-content">
      <h3 className="card-title">{project.title}</h3>

      <p className="tech">{project.technology}</p>

      <p className="desc">{project.description}</p>

      {project.toolsUsed && project.toolsUsed.length > 0 && (
        <div className="tools-used">
          <p className="tools-label">Tools Used:</p>

          <div className="tools-badges">
            {project.toolsUsed.map((tool, index) => (
              <span key={index} className="tool-badge">
                {tool}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>

    <div className="project-buttons">
      {project.liveDemo && (
        <a
          href={project.liveDemo}
          target="_blank"
          rel="noopener noreferrer"
          className="demo-button"
        >
          <FiExternalLink size={18} />
          Live Demo
        </a>
      )}

      {project.github && (
        <a
          href={project.github}
          target="_blank"
          rel="noopener noreferrer"
          className="github-button"
        >
          <AiFillGithub size={20} />
          GitHub
        </a>
      )}
    </div>
  </div>
))}
        </div>
      </div>
    </section>
  );
};

