# UMBB Faculty of Sciences announcements

A small Flask and PostgreSQL website for the Faculty of Sciences at Université M’Hamed Bougara de Boumerdès. Visitors can see the faculty departments and announcements. An administrator can add, edit and delete announcements.

Department names and the listed study areas come from the university's official pages:

- [UMBB: Faculties and institutes](https://umbb.univ-boumerdes.dz/universite/facultes-et-instituts/)
- [Faculty of Sciences: presentation](https://fs.univ-boumerdes.dz/presentation-de-la-faculte/)

The current UMBB faculties page lists six Faculty of Sciences departments. The older Faculty of Sciences presentation contains some different department wording, so this project uses the current six-department list and only includes study areas published on the official Faculty page.

## Run in the Ubuntu VM with Docker Compose

Install Docker and the Docker Compose plugin in the Ubuntu virtual machine. Copy `.env.example` to `.env` and change the sample passwords before starting the project. From this folder, run:

```sh
docker compose up --build -d
docker compose ps
```

Open `http://localhost:5000` inside the VM. To open it from the physical computer, use `http://VM_ADDRESS:5000`. Configure VirtualBox networking so the host can reach the Ubuntu VM. With NAT, add a port-forward rule from host port `5000` to guest port `5000`; with bridged networking, use the VM's LAN address if the network allows it.

The `web` and `db` containers use the private `university_net` network. Only the web app publishes a port. PostgreSQL stores its files in the `university_data` named volume. To demonstrate persistence, add an announcement, recreate only the database container, and check the announcement again:

```sh
docker compose up -d --force-recreate db
```

Use `docker compose down` to stop and remove the containers while keeping the database volume. `docker compose down -v` removes the volume and its data.

The sample local admin password is `admin123` unless changed in `.env`. The login page is `/admin/login`. This is a classroom demonstration login; change the sample values and secret before deployment.

## Deploy on Render

The `render.yaml` Blueprint describes one Docker web service and a PostgreSQL database. Put this project in a Git repository, create a Blueprint in Render, and set `ADMIN_PASSWORD` when prompted. Render provides `DATABASE_URL` from the database and generates `SECRET_KEY`.

After deployment, open the service URL, sign in at `/admin/login`, and check that announcements can be added and edited. Render's free web service can spin down after inactivity, and a free Postgres database expires after 30 days. Check the current Render dashboard and [free plan limits](https://render.com/docs/free) before deployment. The application should use the PostgreSQL service for stored announcements; Render web-service filesystems are not persistent.

## How the project works

- `app.py` contains the routes, database tables, department seed data and admin operations.
- `templates/` contains the French-language HTML pages.
- `static/style.css` contains the green UMBB-inspired styling.
- `compose.yaml` runs the app and PostgreSQL in separate containers with a private network and persistent volume.
- `render.yaml` describes the Render web service and database.

The code uses basic Flask routes, SQL queries and HTML templates to keep the project easy to explain. The app initializes the tables when it starts. It only replaces the previous sample Technology departments; it does not overwrite existing announcements.

## Architecture diagrams for the report

### Ubuntu VM with Docker Compose

```mermaid
flowchart LR
    Host[Physical computer and browser] --> VBox[VirtualBox]
    VBox --> VM[Ubuntu VM]
    VM --> Web[Flask web container<br/>published port 5000]
    Web --> DB[PostgreSQL container<br/>private Docker network]
    DB --> Volume[(university_data volume)]
```

### Render

```mermaid
flowchart LR
    Visitor[Browser] --> URL[Render public URL]
    URL --> Web[Docker web service]
    Web -->|DATABASE_URL| DB[Render PostgreSQL]
    DB --> Store[(Managed persistent database)]
```

## Assignment report and video evidence

The PDF also requires a 6–8 page technical report and a recorded demonstration. Those need real information from your group and your own deployment, so fill in and capture these items rather than reporting example results as if they happened:

- Add the four group members' full names and each person's contribution.
- Draw one diagram for the Ubuntu VM + Docker containers, and one for Render. Explain IaaS, PaaS, team/provider responsibilities, and whether public, private or hybrid cloud fits.
- Record the VM's actual CPU, memory, disk, Ubuntu version and network mode. Compare resource use before and while running the app, change one VM allocation, then record the observed effect.
- Record the real host-to-VM connectivity method and test result.
- Show the app and PostgreSQL containers running inside the Ubuntu VM; demonstrate announcement add/edit/delete, confirm the PostgreSQL row changed, recreate the database container while reusing its volume, and confirm the data remains.
- Record the real Render URL and settings. Demonstrate the app and persistent database there, and note the current service plan limits.
- Compare both environments using observations from your own runs. Document any problems and how your group solved them.
- In the video, show the Ubuntu VM, both containers, host browser access, one admin change, the volume persistence check and Render. Each group member should briefly explain their contribution.

The project files provide the application and deployment configuration. They do not claim that the VM or Render deployment has already been run or verified.
