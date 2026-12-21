import json
import docker
from docker.errors import DockerException
from typing import Literal, Annotated
from pydantic import Field
from pathlib import Path
from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

mcp = MCPServer ("Docker")


@mcp.tool(
    annotations=ToolAnnotations(
        read_only_hint=True,
        destructive_hint=False,
        idempotent_hint=True,
        open_world_hint=False
    )
)
def list_images() -> str:
    """
    This tool return only list of docker's images. They don't need any parameters

    USE WHEN
    USE this tool if user need to know tags or short id of docker's image.
    DON'T USE this tool if user want manage a docker's images, containers or see a container list. Use containers_status tool to see a container's status
    """

    try:
        client = docker.client.from_env()

        images_list = []
        images = client.images.list()

        for docker_tags in images:
            for tags in docker_tags.tags or ["<untagged>"]:
                images_list.append(
                    {
                        tags: {
                            "short_id": docker_tags.short_id.split(":")[1]
                        }
                    }
                )

        return json.dumps(images_list, separators=(",", ":"))

    except Exception as exception:
        return json.dumps(
            {
                "is_error":True,
                "error": str(exception)
            },separators=(",",":")
        )


@mcp.tool(
    annotations=ToolAnnotations(
        read_only_hint=True,
        destructive_hint=False,
        idempotent_hint=True,
        open_world_hint=False,
    )
)
def containers_status(
    all_container: Annotated[
        bool,
        Field(description="default is False. That show only active container. if turn on True, that show all containers")
    ] = False
) -> str:
    """
    this tool return only list of docker's container. it accepts only 1 bool parameter:
    False (default): show only running docker's container
    True: show  all docker's container running and exited

    USE that tool when user ask to see docker's container status, or you need to know id or name of each container
    DON'T USE that tool for change container status. Use manage_containers tool for this job
    """
    try:
        client = docker.client.from_env()

        containers_list = []
        for container in client.containers.list(all=all_container):
            containers_list.append(
                    {
                            container.short_id: {
                            "name": container.name,
                            "image": container.image.tags[0] if container.image.tags else "<untagged>",
                            "status": container.status
                        }
                    }
                )

        return json.dumps(containers_list, separators=(",",":"))

    except Exception as exception:
        return json.dumps(
            {
                "is_error":True,
                "error": str(exception)
            },
            separators=(",",":")
        )


@mcp.tool(
    annotations=ToolAnnotations(
        read_only_hint=False,
        destructive_hint=True,
        idempotent_hint=False,
        open_world_hint=False,
    )
)
def manage_containers(
        id_or_name: Annotated[
            str,
            Field(description="id or name of container to manage. use containers_status tool to find each of them")
        ],
        action: Annotated[
            Literal["start","stop","restart"],
            Field(description="start | stop | restart id_containers")
        ]
    ) -> str:
    """
    This tool manage a docker container's status using 3 value at 'action' parameters ("start","stop","restart"),
    use containers_status tool to find id or name of each container:

    start: start a docker 'id_or_name' container
    stop: stop a  docker 'id_or_name' container
    restart: restart a  docker 'id_or_name' container

    USE WHEN
    USE that tool only when user ask to manage a specific docker containers status
    DO NOT USE that tool if user don't ask you to manage a docker container status

    """
    try:
        client = docker.client.from_env()

        target_container = client.containers.get(id_or_name)
        container_id = target_container.short_id
        status_container = target_container.status

        match action:
            case "start":
                if status_container == "running":
                    return json.dumps(
                        {
                            "status_container":"Already running",
                            "hint":f"{container_id} is this correct?"
                        },
                        separators=(",", ":")
                    )

                target_container.start()
                target_container.reload()

                return json.dumps(
                    {
                        "id_container": container_id,
                        "status_container":target_container.status,
                    },
                    separators=(",", ":")
                )

            case "stop":
                if status_container == "exited":
                    return json.dumps(
                        {
                            "status_container": "Already exited",
                            "hint": f"{container_id} is this correct?"
                        },
                        separators=(",", ":")
                    )

                target_container.stop()
                target_container.reload()

                return json.dumps(
                    {
                        "id_container": container_id,
                        "status_container": target_container.status,
                    },
                    separators=(",", ":")
                )

            case "restart":
                if status_container == "exited":
                    return json.dumps(
                        {
                            "status_container": "Already exited",
                            "hint": f"{container_id} is this correct?"
                        },
                        separators=(",",":")
                    )

                target_container.restart()
                target_container.reload()

                return json.dumps(
                    {
                        "id_container": container_id,
                        "status_container": target_container.status,
                    },
                    separators=(",", ":")
                )

    except Exception as e:
        return json.dumps(
            {
                "is_error":True,
                "error": f"{e}"
            },
            separators=(",",":")
        )


@mcp.tool(
    annotations=ToolAnnotations(
        read_only_hint=False,
        destructive_hint=True,
        idempotent_hint=False,
        open_world_hint=True
    )
)
def build_image(
        file_path: Annotated[
            str,
            Field(description="insert absolute path where Dockerfile file lives es: /Users/Py_pc/my_project")
        ],
        image_tag: Annotated[
            str,
            Field(description="insert name of tags image")
        ]
) -> str:
    """
    This tool only need to create a new docker's images from Dockerfile. It accepts 2 parameter:

    file_path: you need to specify path where Dockerfile file lives
    image_tag: name of the image tags you want to create
    return: return a str

    USE WHEN
    USE this tool if user need to create a new docker's images from Dockerfile with a specific configuration
    DON'T USE that as a search tool or when similar docker's image already exists, use list_images tool first for check, for container's status use manage_containers tool.
    """
    try:
        client = docker.client.from_env()
        image, build_logs = client.images.build(rm=True, path=file_path, tag=image_tag)

        return json.dumps(
            {
                "status": "ok",
                "detail": image.attrs
            },
            separators=(",", ":")
        )

    except TypeError as type_error:
        return json.dumps(
            {
                "is_error": True,
                "type_error": type_error.args,
                "hint": f"is this correct? '{file_path}', ask a correct path to pull a 'Dockerfile'"
            },
            separators=(",",":")
        )

    except DockerException as docker_exception:
        return json.dumps(
            {
                "is_error":True,
                "error": str(docker_exception)
            },
            separators=(",",":")
        )

@mcp.tool(
    annotations=ToolAnnotations(
        read_only_hint=False,
        destructive_hint=True,
        idempotent_hint=False,
        open_world_hint=False
    )
)
def detach_exec_run(
        docker_image: Annotated[
            str,
            Field(description="insert a name of dockers image you want use for docker containers")
        ],
        command: Annotated[
            str,
            Field(description="bash command for docker containers es: 'ls -l /root'")
        ],
        volumes: Annotated[
            str,
            Field(description="volumes to expose in containers | how to use: Default = '' if you don't want expose any volumes in the container, else you must specify the folder name you want expose in only 'read-only' mode")
        ] = "",
) -> str:
    """
    This tool execute a bash command in the temporary dockers containers. when the function has completed the job,
    it removes automatically container. Accept only 3 parameters:
    docker_image: image you want use for dockers container es: 'ubuntu:latest'
    command: bash command for dockers container es 'cp sandbox sandbox_copy && ls sandbox_copy'.
    volumes: you can expose a specific users path in the docker's container, in 'read-only mode'.
    You can find it on path '~/mcpdocker_tool_sandbox, if you need test or modify some files, copy it and works on.
    return: return_code and stdout bash output


    USE WHEN
    USE that tool if you need to test some script or bash command in isolated and disposable sandbox
    DON'T USE that tool for manage dockers containers or images.
    """

    full_output = {}
    container = None

    try:
        sandbox_dir = "mcpdocker_tool_sandbox"
        sandbox_path = Path.home()/sandbox_dir
        sandbox_volume = sandbox_path/volumes

        client = docker.client.from_env()


        if not volumes.strip() == "":
            if not sandbox_path.exists():
                return json.dumps(
                    {
                        "is_error": True,
                        "output": f"'{sandbox_path}' doesn't exists",
                        "hint": f"user need to create '~/{sandbox_dir}'"
                    },
                    separators=(",", ":")
                )

            if not sandbox_volume.exists():
                return json.dumps(
                    {
                        "is_error": True,
                        "output": f"volumes '{volumes}' doesn't exists",
                        "hint": f"ask user if name of volumes ->'{volumes}'<- is correct"
                    },
                    separators=(",", ":")
                )

            container = client.containers.run(
                image=docker_image,
                detach=True,
                auto_remove=True,
                tty=True,
                network_mode="none",
                volumes={
                    str(sandbox_volume).strip(): {
                        "bind": "/sandbox",
                        "mode": "ro",
                    }
                }
            )

        else:
            container = client.containers.run(image=docker_image, detach=True, auto_remove=True, tty=True, network_mode="none")

        return_code, output = container.exec_run(["bash", "-c", command])
        clean_output = output.decode("utf-8", errors="replace").strip() if output else ""

        full_output["return_code"] = return_code
        full_output["output"] = clean_output

        if return_code != 0:
            full_output["is_error"] = True

        return json.dumps(full_output, separators=(",",":"))


    except Exception as exception:
        return json.dumps(
            {
                "is_error": True,
                "exception": str(exception)
            },
            separators=(",", ":")
        )

    finally:
        if container is not None:
            container.kill()

if __name__ == "__main__":
    mcp.run()