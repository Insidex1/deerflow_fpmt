*UNIT, system=SI_m
*SEQUENCES
	*SEQUENCE, name=USER_1, type=USER
		0, 0
		0.0001, 1
		0.0002, 0
		0.0003, 0
		0.0004, 0
	*SEQUENCE, name=USER_2, type=USER
		0, 0
		0.0001, 1
		0.0002, 0
		0.0003, 0
*MATERIALS
	*MATERIAL, name=LE
		*BEHAVIOR, type=DENS
			7800
		*BEHAVIOR, type=LE
			2.1e+11, 0.3
*SECTIONS
	*SECTION, family=TRUSS, name=Section_1, type=HOMOGENEOUS
		*REGION, type=AREA
			NU, 0.5
			MATERIAL, LE
			SHAPE, 0.0025
			PRESTRESS, 0
*ELEMENTS
	*ELEMENT, family=Truss, name=TRUSS2_1, type=TRUSS2
		*BEHAVIOR, type=ERASED
			0
*STEPS
	*STEP, name=Step_initial, type=INITIAL
	*STEP, name=Step_1, type=GENERAL
		*PARAM, type=Time_Step_Control
			TIME, 1, OFF, 0.0001
			CHECK, ON, 100
		*PARAM, type=Damping_Control
			DAMP, ON, 10, 0
		*PARAM, type=MassScaling_Control
			DISABLE
		*PARAM, type=Output_Control
			BYFRAME, 100
			OUTPUT, UT, S, E
*COMPONENTS
	*COMPONENT, name=组件1
		*PARTICLE
			0, 0, 0, 0
			1, 0, 1, 0
			2, 3, 0, 0
			3, 3, 1, 0
			4, 6, 0, 0
			5, 6, 1, 0
			6, 9, 0, 0
			7, 9, 1, 0
		*ELEMENT, elemtypename=TRUSS2_1
			0, 0, 1
			1, 2, 3
			2, 4, 5
			3, 6, 7
			4, 1, 3
			5, 3, 5
			6, 5, 7
			7, 0, 2
			8, 2, 4
			9, 4, 6
			10, 0, 3
			11, 2, 5
			12, 4, 7
		*SETSECTION
			SET, MeshObjectSet39, Section_1
			SET, MeshObjectSet38, Section_1
			SET, MeshObjectSet37, Section_1
			SET, MeshObjectSet36, Section_1
			SET, MeshObjectSet35, Section_1
			SET, MeshObjectSet34, Section_1
			SET, MeshObjectSet33, Section_1
			SET, MeshObjectSet32, Section_1
			SET, MeshObjectSet31, Section_1
			SET, MeshObjectSet30, Section_1
			SET, MeshObjectSet29, Section_1
			SET, MeshObjectSet28, Section_1
			SET, MeshObjectSet27, Section_1
		*SETORIENTATION
		*SET, internal=0, name=MeshObjectSet27, type=MESH_ELEMENT
			11
		*SET, internal=0, name=MeshObjectSet28, type=MESH_ELEMENT
			10
		*SET, internal=0, name=MeshObjectSet29, type=MESH_ELEMENT
			12
		*SET, internal=0, name=MeshObjectSet30, type=MESH_ELEMENT
			1
		*SET, internal=0, name=MeshObjectSet31, type=MESH_ELEMENT
			0
		*SET, internal=0, name=MeshObjectSet32, type=MESH_ELEMENT
			3
		*SET, internal=0, name=MeshObjectSet33, type=MESH_ELEMENT
			2
		*SET, internal=0, name=MeshObjectSet34, type=MESH_ELEMENT
			5
		*SET, internal=0, name=MeshObjectSet35, type=MESH_ELEMENT
			4
		*SET, internal=0, name=MeshObjectSet36, type=MESH_ELEMENT
			7
		*SET, internal=0, name=MeshObjectSet37, type=MESH_ELEMENT
			6
		*SET, internal=0, name=MeshObjectSet38, type=MESH_ELEMENT
			9
		*SET, internal=0, name=MeshObjectSet39, type=MESH_ELEMENT
			8
		*SET, internal=0, name=对象组52, type=MESH_PARTICLE
			1
		*SET, internal=0, name=对象组53, type=MESH_PARTICLE
			0
		*SET, internal=0, name=对象组54, type=MESH_PARTICLE
			3
		*SET, internal=0, name=对象组55, type=MESH_PARTICLE
			2
		*SET, internal=0, name=对象组56, type=MESH_PARTICLE
			5
		*SET, internal=0, name=对象组57, type=MESH_PARTICLE
			4
		*SET, internal=0, name=对象组58, type=MESH_PARTICLE
			7
		*SET, internal=0, name=对象组59, type=MESH_PARTICLE
			6
*ASSEMBLY
	*COMPONENTINSTANCE, component=组件1, name=组件1-1
		*TRANSFORM
			1, 0, 0, 0
			0, 1, 0, 0
			0, 0, 1, 0
*ENGELEMENTS
*PARTIADDPROPS
*COORDINATES
*FUNCTIONS
*FRACTURES
*LOADS
	*LOAD, end_step=NULL, name=CF_1, start_step=Step_1, type=CF
		SET, 组件1-1.对象组58
		VALUE, 0, -2e+07, 0, 0, 0, 0
		AMPLITUDE, USER_2
		COR, Global
*BOUNDARYS
	*BOUNDARY, end_step=NULL, name=D_1, start_step=Step_1, type=D
		SET, 组件1-1.对象组52
		VALUE, 0, 0, 0, 0, 0, 0
		AMPLITUDE, INSTANT
		COR, Global
	*BOUNDARY, end_step=NULL, name=D_2, start_step=Step_1, type=D
		SET, 组件1-1.对象组53
		VALUE, 0, 0, 0, 0, 0, 0
		AMPLITUDE, INSTANT
		COR, Global
*CONSTRAINTS
