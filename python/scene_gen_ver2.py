from isaacsim import SimulationApp
simulation_app = SimulationApp({"headless": True})

import json
#with open("/home/cubox/ochansol/omniverse_nucleus_server/Kit/Isaac-Sim/4.2/user.config.json", 'r') as f:
#    config = json.load(f)
#config["headless"] = False

#simulation_app = SimulationApp(config)


from omni.isaac.core import World
from omni.isaac.core.utils.stage import add_reference_to_stage

import numpy as np
# import Robot_task_suction_2cup as Robot_task

import omni.isaac.core.prims as Prims
from omni.isaac.core.utils.rotations import euler_angles_to_quat
import omni.isaac.core.utils.rotations as rot_utils
import omni.isaac.core.utils.prims as prim_utils
import omni



from omni.isaac.core.utils.extensions import enable_extension
enable_extension("omni.kit.asset_converter")
# enable_extension("omni.kit.renderer.iray")

import omni.kit.asset_converter

import asyncio
import omni.replicator.core as rep
from pxr import Usd,UsdShade, Sdf


import omni.graph.core as og
import omni.kit.commands
import os
import shutil
import json

import carb.settings
settings = carb.settings.get_settings()

from scipy.io import loadmat
import numpy as np

import omni.isaac.core.utils.bounds as bounds_utils
from omni.isaac.debug_draw import _debug_draw

from omni.physx.scripts.physicsUtils import *
import argparse
parser = argparse.ArgumentParser()
parser.add_argument("--scene_num", type=int, default = 1)
parser.add_argument("--output_path", type=str, default = "/nas/Dataset/2025_Korea_Mat/test/test")
parser.add_argument("--bin_path", type=str, default = "/home/uon/ochansol/isaac_code/python/binpacking/planning/data/Bin_data/exhibition_bin_margin.json")
parser.add_argument("--offline_item_path", type=str, default = "/home/uon/ochansol/isaac_code/python/binpacking/planning/data/Item_data/exhibition/real_object_chansol.json")
parser.add_argument("--this_dir", type=str, default ="/home/uon/ochansol/isaac_code/python/2025koreamat/python")


args = parser.parse_args()



import sys
sys.path.append(args.this_dir + "/utils")
sys.path.append(args.this_dir + "/../../binpacking/planning")
import main as Packing
import cs_utils as cs
import cs_rep_utils as csr
import light_set as light
import sanjabu_Writer as sw
import box_rep
from fov_to_focal_length import fov_to_focal_length


Box_usd_root_path = "/nas/ochansol/3d_model/2025_aw_box/USD"
box_path_list = [i for i in os.listdir(Box_usd_root_path) if i.split(".")[-1] == "usd"]
# import pdb;pdb.set_trace()

# Box_mat_path = "/nas/ochansol/isaac/sungjun/Box_model/Tape_mat/Box_mat.usd"

chicken_box_path = "/nas/ochansol/isaac/USD/Box_model/chicken_box.usd"

env_conf = {
    "name": "Cubox",
    "usd_path": "/nas/ochansol/isaac/2025korea_mat/USD/env.usd",
    "materials_path" : "/nas/ochansol/isaac/2025korea_mat/USD/env_mat.usd",
    "position":[0, 0, 0],
    "orientation":[90,0,0],
    "scale":[0.01,0.01,0.01]
}
output_path =  args.output_path


cam_conf = {
    "name":"",
    "pixel_size" : 0.00125,
    "rgb_fov" : [90,59],
    "depth_fov" : [75,65],
    "rgb_output_size" : (1920,1080),# min object 1920*1280 = 96*54( 5% ),
    "depth_output_size" : (640,576),
    "clipping_range" : (0.0001, 100000),
    "focus_distance" : 0,
    "f_stop" : 0,
    "cam_poses" : [],
}

writer_dict = {
    "rgb"                           : True,
    "bounding_box_2d_loose"         : False,
    "bounding_box_2d_tight"         : True,
    "bounding_box_3d"               : False,
    "distance_to_camera"            : False,
    "distance_to_image_plane"       : True,
    "instance_segmentation"         : True,
    "instance_id_segmentation"      : False,
    "normals"                       : False,
    "semantic_segmentation"         : False,
    "use_common_output_dir"         : True,
    "pointcloud_include_unlabelled" : False,
    "pointcloud"                    : False,
    "camera_params"                 : True,

}
os.makedirs(os.path.join(output_path,"conf"), exist_ok=True)
my_world = World(stage_units_in_meters=1.0)
stage = omni.usd.get_context().get_stage()

import time



# from pynput import keyboard
# key_state=""
# def on_press(key):
#     global key_state
#     try:
#         if key.char == 'r':
#             key_state = "r"
#         elif key.char == 'n':
#             key_state = "n"
#         elif key.char == 'p':
#             key_state = "p"
#         elif key.char == 'b':
#             key_state = "b"
#     except AttributeError:
#         pass
# listener = keyboard.Listener(on_press=on_press)
# listener.start()
scene_num = args.scene_num
max_scene_num = scene_num+ 200

while scene_num < max_scene_num:
    
    # init_time = time.time()
    if scene_num !=0:
        omni.usd.get_context().new_stage()
        my_world = World(stage_units_in_meters=1.0)
        stage = omni.usd.get_context().get_stage()

    my_world.reset()
    my_world.stop()
    
    settings.set("/rtx/pathtracing/spp", 1) 
    settings.set("/rtx/pathtracing/totalSpp", 150)
    settings.set("/rtx/pathtracing/maxBounces", 12)
    settings.set("/rtx/pathtracing/maxSpecularAndTransmissionBounces", 12)


    mat_usd = add_reference_to_stage(usd_path=env_conf["materials_path"],
                                    prim_path="/World/Materials")
    env_usd = add_reference_to_stage(usd_path=env_conf["usd_path"], 
                                        prim_path="/World/"+env_conf["name"])

    env_prim = Prims.XFormPrim(name =env_conf["name"], prim_path="/World/"+env_conf["name"], 
                                position = env_conf["position"], 
                                orientation = rot_utils.euler_angles_to_quat( env_conf["orientation"], degrees = True), 
                                scale = env_conf["scale"] )
    env_demo_prim = Prims.XFormPrim(name = "Demo", prim_path="/World/" + env_conf["name"]+"/Demo", scale=[100,100,100])

    # import pdb;pdb.set_trace()
    light_list = csr.find_lights(env_usd)
    Back_light = [i for i in light_list if "Back_light" in str(i.GetPath())]
    Near_light = [i for i in light_list if "Near_light" in str(i.GetPath())]
    Moving_list = [i for i in light_list if "Moving" in str(i.GetPath())]
    Back_Lights = light.Light(Back_light)
    Near_Lights = light.Light(Near_light)
    Moving_Lights = light.Light(Moving_list)

    

    planes = csr.find_targets(env_usd,["Mesh"])
    planes = [i for i in planes if "Demo" not in str(i.GetPath())]

    demo_mesh = csr.find_targets(env_usd,["Mesh"])
    demo_mesh = [i for i in demo_mesh if "Demo" in str(i.GetPath())]

    materials = csr.find_targets(mat_usd,["Material"])
    materials = [UsdShade.Material.Get(stage, mat.GetPath()) for mat in materials]

    demo_materials = csr.find_targets(env_usd,["Material"])
    demo_materials = [UsdShade.Material.Get(stage, mat.GetPath()) for mat in demo_materials if "Demo" in str(mat.GetPath())]
 
    ############################## camera set


    isaac_cam_dict = fov_to_focal_length(cam_conf["rgb_fov"], cam_conf["pixel_size"], cam_conf["rgb_output_size"])

    cam_conf["isaac_focal_length"] = isaac_cam_dict["isaac_focal_length"]
    cam_conf["horizontal_aperture"] = isaac_cam_dict["horizontal_aperture"]
    cam_conf["intrinsic_isaac"] = isaac_cam_dict["intrinsic_matrix"]

    cam_position = [1.055, 0.451, 2.1]
    top_view_camera = rep.create.camera(
        position = cam_position,
        rotation = [0,-90,180],
        # look_at =obj_rep_list[0].node,
        focal_length = cam_conf["isaac_focal_length"], 
        focus_distance =cam_conf["focus_distance"], 
        f_stop = cam_conf["f_stop"], 
        horizontal_aperture = cam_conf["horizontal_aperture"],
        clipping_range = cam_conf["clipping_range"])

    cam_conf1 = cam_conf.copy()
    cam_conf1["name"] = "top_view_camera"




    ################################# render set
    render_product_top = rep.create.render_product(top_view_camera, cam_conf["rgb_output_size"])
    writer = rep.WriterRegistry.get("SanjabuWriter")
    writer.initialize(
        output_dir                      = output_path,
        rgb                             = writer_dict["rgb"],
        bounding_box_2d_loose           = writer_dict["bounding_box_2d_loose"],
        bounding_box_2d_tight           = writer_dict["bounding_box_2d_tight"],
        bounding_box_3d                 = writer_dict["bounding_box_3d"],
        distance_to_camera              = writer_dict["distance_to_camera"],
        distance_to_image_plane         = writer_dict["distance_to_image_plane"],
        instance_segmentation           = writer_dict["instance_segmentation"],
        normals                         = writer_dict["normals"],
        semantic_segmentation           = writer_dict["semantic_segmentation"],
        use_common_output_dir           = writer_dict["use_common_output_dir"],
        pointcloud_include_unlabelled   = writer_dict["pointcloud_include_unlabelled"],
        pointcloud                      = writer_dict["pointcloud"],
        camera_params                   = writer_dict["camera_params"],
    )
    writer.set_path(output_path,
                    rgb_path = "rgb",
                    bounding_box_path = "bbox",
                    distance_to_image_plane_path = "depth",
                    instance_segmentation_path = "inst_seg",
                    pointcloud_path = "pointcloud")
    writer.set_cam_name_list([cam_conf1["name"]])

    writer.attach([render_product_top])

    rep.orchestrator.pause()
    rep.orchestrator.set_capture_on_play(False)






    ######### init 

    Set_prim_position =[np.random.uniform(1.05,1.25),np.random.uniform(0.32,0.52),1.056049]
    # Set_prim_orientation = rot_utils.euler_angles_to_quat([0,0,np.random.uniform(0,360)], degrees = True)
    Set_prim_orientation = rot_utils.euler_angles_to_quat([0,0,np.random.choice((0,90,180,270))], degrees = True)
    Set_prim = Prims.XFormPrim(name = "Set", prim_path="/Replicator/Set", position = [0,0,0], orientation = [1,0,0,0], scale = [1,1,1])
    
    chicken_box_usd  = add_reference_to_stage(usd_path = chicken_box_path, prim_path=f"/Replicator/Set/Chicken_Box")
    chicken_box_mesh = csr.find_targets(chicken_box_usd,["Mesh"])
    chicken_box_orientation = rot_utils.euler_angles_to_quat([180,0,0], degrees = True)
    chicken_box_prim = Prims.XFormPrim(name = "Chicken_Box", prim_path=f"/Replicator/Set/Chicken_Box",
                                    position = [-0.25,-0.17,0],
                                    orientation = chicken_box_orientation,
                                    scale = [1,1,1])

    # chicken_box_prim.set_visibility(False)


    chicken_box_mat = csr.find_targets(chicken_box_usd,["Material"])
    chicken_box_mat = [UsdShade.Material.Get(stage, mat.GetPath()) for mat in chicken_box_mat]
    
    Set_prim.set_world_pose(position = Set_prim_position, orientation = Set_prim_orientation)
    # pack_usd = add_reference_to_stage(usd_path = os.path.join(palletized_paths, pack_path), prim_path=f"/World/Palletized/{pack_name}")
    # pack_prim = Prims.XFormPrim(name = pack_name, prim_path=f"/World/Palletized/{pack_name}",
    #                                 position = [0,0,chicken_box_depth],
    #                                 orientation = rot_utils.euler_angles_to_quat([90,0,0], degrees = True),
    #                                 scale = [1,1,1])


    
    # pack_prim = csr.find_targets(pack_prim.prim,["Xform"])
    # boxes_in_pallet = []
    # for prim in pack_prim:
    #     if prim.HasPayload() and "Box" in prim.GetName():
    #         box_in_pal_rep = box_rep.Box_In_Pal_Rep(prim)
    #         boxes_in_pallet.append(box_in_pal_rep)
    #         box_in_pal_rep.set_change_scotch_mat(np.random.choice(tape_materials))
    #         box_in_pal_rep.set_change_body_mat(np.random.choice(box_materials))
            
    # Lights.random_trans(0.8, [2])
    Back_Lights.random_exposure(val = 0.3, default_exposure = np.random.uniform(3,3.6) )
    Near_Lights.random_exposure(val = 1.2, default_exposure = np.random.uniform(1,2.3) )
    Moving_Lights.random_exposure(val = 1, default_exposure = np.random.uniform(0,0.6) )
    Moving_Lights.random_temp(val = 500, default_temp = 6000)
    Moving_Lights.random_trans(val = 0.6)
    Lights_conf = [Back_Lights.get_all_state(), Near_Lights.get_all_state(), Moving_Lights.get_all_state()]

    [UsdShade.MaterialBindingAPI(mesh).Bind(np.random.choice(materials)) for mesh in planes]
    [UsdShade.MaterialBindingAPI(mesh).Bind(np.random.choice(chicken_box_mat)) for mesh in chicken_box_mesh]
    [UsdShade.MaterialBindingAPI(mesh).Bind(np.random.choice(demo_materials)) for mesh in demo_mesh]



    packer = Packing.get_exhibition(
        problem_type="offline", model="ZoneFit", 
        bin_path= args.bin_path, 
        offline_item_path = args.offline_item_path)

    box_rep_count_dict = {}
    max_depth = 0

    with top_view_camera:
        # random_pos = np.random.uniform(-0.2,0.2,3) + cam_position
        random_pos = np.array([np.random.uniform(0.0,0.04), np.random.uniform(-0.04, 0.04), np.random.uniform(-0.15,0.05)]) + cam_position ### depth min + 1.2
        rep.modify.pose(position = random_pos )#,rotation = [0,-90,np.random.choice([0,90,180,270])] )


    box_rep_list = []
    itm_list =packer.bins[0].itemTree.in_order_traversal()
    # item.partno 순으로 정렬
    itm_list = sorted(itm_list, key=lambda x: x.partno)
    for idx_item, item in enumerate(itm_list):
        for box_path in box_path_list:
            init_time = time.time()
            box_name = box_path.split("_")[0] +"_"+ box_path.split("_")[1]
            if item.name == box_name:

                # Light random set
                Back_Lights.random_exposure(val = 0.3, default_exposure = np.random.uniform(3,3.6) )
                Near_Lights.random_exposure(val = 1.1, default_exposure = np.random.uniform(0,1.5) )
                Near_Lights.random_trans(val = 0.3)
                Near_Lights.random_temp(val = 500, default_temp = 6000)
                Moving_Lights.random_exposure(val = 1, default_exposure = np.random.uniform(-0.5,0.1) )
                Moving_Lights.random_temp(val = 500, default_temp = 6000)
                Moving_Lights.random_trans(val = 0.6)


                # chicken box random set
                if np.random.randint(0,2) == 0:
                    chicken_box_prim.set_visibility(True)
                else:
                    chicken_box_prim.set_visibility(False)

                # camera random set
                with top_view_camera:
                    # random_pos = np.random.uniform(-0.2,0.2,3) + cam_position
                    random_pos = np.array([np.random.uniform(0.0,0.04), np.random.uniform(-0.04, 0.04), np.random.uniform(-0.15,0.1)]) + cam_position ### depth min + 1.2
                    rep.modify.pose(position = random_pos )#,rotation = [0,-90,np.random.choice([0,90,180,270])] )


                ####### box_attr set
                split = box_path.split("_")
                width  = int(split[2].split("cm")[0] if len(split[-1].split("x")) <= 1 else split[2].split(".")[0].split("x")[0])/1000 ,
                height = int(split[2].split("cm")[0] if len(split[-1].split("x")) <= 1 else split[2].split(".")[0].split("x")[1])/1000,
                depth  = int(split[2].split("cm")[0] if len(split[-1].split("x")) <= 1 else split[2].split(".")[0].split("x")[2])/1000,
                quat = item.getResult()[3:]
                euler = rot_utils.quat_to_euler_angles([quat[3],quat[0],quat[1],quat[2]], degrees = True)
                position = np.array([float(i) for i in item.getResult()[:3]]).astype(np.float32)/1000
                position += np.array([-0.26,-0.17,0.015])#np.array([-0.25,-0.17,0.015])
                if np.sum(euler) != 0:
                    position[1]+= width
    
                    
                ####### box_obj set   
                box_rep_count_dict[box_name] = box_rep_count_dict.get(box_name,0)+1
                box_rep_name = f"{box_name}_NO{box_rep_count_dict[box_name] :02d}"


                box = box_rep.Box_Rep( usd_path = os.path.join(Box_usd_root_path, box_path),
                                prim_path = "Set",
                                class_name = box_rep_name,
                                width = width,
                                height = height,
                                depth = depth,
                                split = True, 
                                scale = [0.01,0.01,0.01],
                                position = position,
                                rotation = np.array([90,0,0])+ euler,)

                print("box_name : ",box_name)
                my_world.reset()
                my_world.stop()

                box_rep_list.append(box)

                ###################### writer set

                print("scene_num : ",scene_num)
                rep.orchestrator.run()
                rep.orchestrator.step()
                rep.orchestrator.pause()
                writer.set_frame(scene_num)

                settings.set("/rtx/rendermode", "PathTracing")


                # rep.orchestrator.run()
                rep.orchestrator.step()
                # rep.orchestrator.pause()
                # print("spp complete")


                obj_conf = []
                for OBJ in box_rep_list:
                    pose = OBJ.get_pose()
                    scale = OBJ.get_scale()
                    obj_conf.append({
                        "class" : OBJ.class_name,
                        "usd_path" : OBJ.usd_path,
                        "translate" : pose["translation"],
                        "orient" : pose["rotation"],
                        "scale" : scale,
                    })
                    
                cam_conf1["cam_poses"] = np.array(csr.cal_cam_tf(top_view_camera)).T.tolist()

                save_conf = {
                    "envs": env_conf,
                    "objects" : obj_conf,
                    "cameras" : cam_conf1,
                    "lights" : Lights_conf,
                }

                with open(output_path+f"/conf/{scene_num:04d}.json", 'w') as f:
                    json.dump(save_conf, f, indent=4)

                print("duration : ", time.time()-init_time)
                scene_num += 1


simulation_app.close()
