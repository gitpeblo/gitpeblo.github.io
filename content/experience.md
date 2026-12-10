---
title: 'Experience'
date: 2023-10-24
type: landing

design:
  spacing: '5rem'

# Note: `username` refers to the user's folder name in `content/authors/`

# Page sections
sections:
  - block: resume-experience
    content:
      username: admin
    design:
      # Hugo date format
      date_format: '2006'
      # Education or Experience section first?
      is_education_first: false
  - block: resume-skills
    content:
      title: Skills
      username: admin
    design:
      show_skill_percentage: false
  - block: experience-tools
    content:
      title: Tools
      items:
        - name: Python
          icon: devicon/python
        - name: Perl
          icon: devicon/perl
        - name: C++
          icon: devicon/cplusplus
        - name: TensorFlow
          icon: devicon/tensorflow
        - name: PyTorch
          icon: devicon/pytorch
        - name: JAX
          icon: bolt
        - name: scikit-learn
          icon: devicon/scikitlearn
        - name: PennyLane
          icon: cube-transparent
        - name: GPT API
          icon: chat-bubble-left-ellipsis
        - name: Hugging Face AI Agents
          icon: cpu-chip
        - name: Git
          icon: devicon/git
        - name: Streamlit
          icon: devicon/streamlit
        - name: Apache Kafka
          icon: devicon/apachekafka
        - name: Docker
          icon: devicon/docker
        - name: Kubernetes
          icon: devicon/kubernetes
        - name: Neo4j
          icon: devicon/neo4j
    design:
      spacing:
        padding: ['0', '0', '5rem', '0']
  - block: resume-languages
    content:
      title: Languages
      username: admin
---
